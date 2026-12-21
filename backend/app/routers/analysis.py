from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.core.auth_dependency import get_current_user
from app.core.exceptions import FileValidationError
from app.core.ratelimit import rate_limit
from app.db.database import get_db
from app.models.user import User
from app.repositories import analysis_repository, job_description_repository, resume_repository
from app.schemas.analysis import (
    AnalysisHistorySummary,
    AnalysisPreviewRequest,
    AnalysisPreviewResponse,
    RunAnalysisRequest,
)
from app.services.analysis_engine import run_resume_job_analysis
from app.services.pdf_generator import generate_analysis_pdf_report

router = APIRouter(prefix="/api/v1/analysis", tags=["Analysis Engine"])

# Analysis is CPU-bound (scikit-learn + PDF); throttle to keep a free instance responsive.
preview_limit = rate_limit("analysis-preview", limit=10, window_seconds=3600)
run_limit = rate_limit("analysis-run", limit=30, window_seconds=3600)
report_limit = rate_limit("analysis-report", limit=20, window_seconds=3600)


@router.post(
    "/preview",
    response_model=AnalysisPreviewResponse,
    status_code=status.HTTP_200_OK,
    summary="Stateless preview analysis endpoint",
    description="Accepts raw cleaned resume text and job description text to execute the matching pipeline.",
    dependencies=[Depends(preview_limit)],
)
async def preview_analysis(payload: AnalysisPreviewRequest):
    if not payload.resume_text or not payload.resume_text.strip():
        raise FileValidationError("Resume text payload cannot be empty.")

    if not payload.job_description_text or not payload.job_description_text.strip():
        raise FileValidationError("Job description text payload cannot be empty.")

    return run_resume_job_analysis(
        resume_text=payload.resume_text,
        job_description_text=payload.job_description_text,
    )


@router.post(
    "/run",
    response_model=AnalysisPreviewResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Execute analysis engine and save result to database",
    description="Runs the analysis engine on an authenticated user's uploaded resume and job description, persisting the result.",
    dependencies=[Depends(run_limit)],
)
async def run_and_save_analysis(
    payload: RunAnalysisRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # 1. Verify user owns the resume
    resume = resume_repository.get_resume_by_id(
        db, resume_id=payload.resume_id, user_id=current_user.id
    )
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found or unauthorized.",
        )

    if not payload.job_description_text or not payload.job_description_text.strip():
        raise FileValidationError("Job description text cannot be empty.")

    # 2. Run Analysis Engine (no DB writes yet, so a failure leaves nothing behind)
    analysis_result = run_resume_job_analysis(
        resume_text=resume.raw_text,
        job_description_text=payload.job_description_text,
    )
    result_dict = analysis_result.model_dump()

    # 3. Persist JD + analysis in one transaction; roll back both on failure.
    try:
        jd = job_description_repository.create_job_description(
            db=db,
            user_id=current_user.id,
            raw_text=payload.job_description_text,
            title=payload.job_title,
            commit=False,
        )

        result_dict.update(
            resume_id=resume.id,
            job_description_id=jd.id,
            job_title=jd.title,
        )

        analysis_record = analysis_repository.create_analysis(
            db=db,
            user_id=current_user.id,
            resume_id=resume.id,
            job_description_id=jd.id,
            overall_score=analysis_result.overall_score,
            result_json=dict(result_dict),  # copy so the later in-place update is not missed by SQLAlchemy
            commit=False,
        )
        result_dict.update(
            id=analysis_record.id,
            analysis_id=analysis_record.id,
            created_at=analysis_record.created_at.isoformat() if analysis_record.created_at else None,
        )
        # Stored JSON carries the final IDs so PDF/report reads do not need a join.
        analysis_record.result_json = result_dict
        db.commit()
    except Exception:
        db.rollback()
        raise

    db.refresh(analysis_record)
    return AnalysisPreviewResponse(**result_dict)


@router.get(
    "/history",
    response_model=list[AnalysisHistorySummary],
    status_code=status.HTTP_200_OK,
    summary="Get authenticated user's analysis history",
)
async def get_analysis_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    records = analysis_repository.get_user_analyses(
        db, user_id=current_user.id, skip=skip, limit=limit
    )
    return [
        AnalysisHistorySummary(
            id=rec.id,
            overall_score=rec.overall_score,
            resume_id=rec.resume_id,
            resume_filename=rec.resume.original_filename if rec.resume else None,
            job_description_id=rec.job_description_id,
            job_title=rec.job_description.title if rec.job_description else None,
            created_at=rec.created_at,
        )
        for rec in records
    ]


@router.get(
    "/{analysis_id}",
    response_model=AnalysisPreviewResponse,
    status_code=status.HTTP_200_OK,
    summary="Get single analysis details by ID (user isolated)",
)
async def get_single_analysis(
    analysis_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = analysis_repository.get_analysis_by_id(
        db, analysis_id=analysis_id, user_id=current_user.id
    )
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not found or unauthorized.",
        )

    res_json = record.result_json.copy() if isinstance(record.result_json, dict) else {}
    res_json["id"] = record.id
    res_json["analysis_id"] = record.id
    res_json["resume_id"] = record.resume_id
    res_json["job_description_id"] = record.job_description_id
    res_json["job_title"] = record.job_description.title if record.job_description else None
    res_json["created_at"] = record.created_at.isoformat() if record.created_at else None

    return AnalysisPreviewResponse(**res_json)


@router.get(
    "/{analysis_id}/report",
    status_code=status.HTTP_200_OK,
    summary="Download PDF analysis report (authenticated & user isolated)",
    dependencies=[Depends(report_limit)],
)
async def download_analysis_report(
    analysis_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = analysis_repository.get_analysis_by_id(
        db, analysis_id=analysis_id, user_id=current_user.id
    )
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis report not found or unauthorized.",
        )

    analysis_data = record.result_json if isinstance(record.result_json, dict) else {}
    resume_filename = record.resume.original_filename if record.resume else None
    job_title = record.job_description.title if record.job_description else None

    pdf_bytes = generate_analysis_pdf_report(
        analysis_data=analysis_data,
        candidate_name=getattr(current_user, "full_name", None) or current_user.email,
        resume_filename=resume_filename,
        job_title=job_title,
        analysis_id=analysis_id,
    )

    safe_id = analysis_id.replace("-", "")[:8]
    filename = f"HireLens_Report_{safe_id}.pdf"

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.delete(
    "/{analysis_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete an analysis record owned by current user",
)
async def delete_analysis(
    analysis_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    success = analysis_repository.delete_analysis_by_id(
        db, analysis_id=analysis_id, user_id=current_user.id
    )
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not found or unauthorized.",
        )

    return {"message": "Analysis deleted successfully.", "analysis_id": analysis_id}
