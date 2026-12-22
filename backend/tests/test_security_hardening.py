import uuid

from app.services.pdf_generator import generate_analysis_pdf_report


def test_security_headers_present(client):
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    assert res.headers["x-content-type-options"] == "nosniff"
    assert res.headers["x-frame-options"] == "DENY"
    assert res.headers["referrer-policy"] == "no-referrer"
    assert "frame-ancestors 'none'" in res.headers["content-security-policy"]
    assert res.headers["cache-control"] == "no-store"


def test_cors_rejects_unlisted_origin(client):
    res = client.options(
        "/api/v1/auth/login",
        headers={
            "Origin": "https://attacker.example",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert "access-control-allow-origin" not in {k.lower() for k in res.headers}


def test_cors_rejects_arbitrary_vercel_subdomain(client):
    res = client.options(
        "/api/v1/auth/login",
        headers={
            "Origin": "https://someone-else.vercel.app",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert "access-control-allow-origin" not in {k.lower() for k in res.headers}


def test_register_rejects_short_password(client):
    res = client.post("/api/v1/auth/register", json={"email": "short@example.com", "password": "short12"})
    assert res.status_code == 422


def test_login_is_rate_limited(client, create_test_user):
    create_test_user(email="throttle@example.com", password="Password123!")
    statuses = [
        client.post(
            "/api/v1/auth/login",
            data={"username": "throttle@example.com", "password": "wrong-password"},
        ).status_code
        for _ in range(12)
    ]
    assert 429 in statuses
    assert statuses[-1] == 429


def test_delete_resume_removes_it(client, create_test_user, create_sample_pdf_bytes):
    user = create_test_user(email="deleter@example.com")
    resume_id = client.post(
        "/api/v1/resumes/upload",
        files={"file": ("r.pdf", create_sample_pdf_bytes(), "application/pdf")},
        headers=user["headers"],
    ).json()["id"]

    assert client.delete(f"/api/v1/resumes/{resume_id}", headers=user["headers"]).status_code == 200
    assert client.get(f"/api/v1/resumes/{resume_id}", headers=user["headers"]).status_code == 404
    assert client.get("/api/v1/resumes", headers=user["headers"]).json() == []


def test_delete_resume_is_user_isolated(client, create_test_user, create_sample_pdf_bytes):
    owner = create_test_user(email="owner@example.com")
    other = create_test_user(email="other@example.com")
    resume_id = client.post(
        "/api/v1/resumes/upload",
        files={"file": ("r.pdf", create_sample_pdf_bytes(), "application/pdf")},
        headers=owner["headers"],
    ).json()["id"]

    assert client.delete(f"/api/v1/resumes/{resume_id}", headers=other["headers"]).status_code == 404
    assert client.get(f"/api/v1/resumes/{resume_id}", headers=owner["headers"]).status_code == 200


def test_delete_resume_unauthenticated(client):
    assert client.delete(f"/api/v1/resumes/{uuid.uuid4()}").status_code == 401


def test_analysis_run_is_transactional_on_failure(
    client, db, create_test_user, create_sample_pdf_bytes, monkeypatch
):
    """If saving the analysis fails, no orphan job description may remain."""
    import pytest

    from app.models.job_description import JobDescription
    from app.routers import analysis as analysis_router

    user = create_test_user(email="txn@example.com")
    resume_id = client.post(
        "/api/v1/resumes/upload",
        files={"file": ("r.pdf", create_sample_pdf_bytes(), "application/pdf")},
        headers=user["headers"],
    ).json()["id"]

    def _boom(*_args, **_kwargs):
        raise RuntimeError("simulated failure")

    monkeypatch.setattr(analysis_router.analysis_repository, "create_analysis", _boom)

    with pytest.raises(RuntimeError, match="simulated failure"):
        client.post(
            "/api/v1/analysis/run",
            json={"resume_id": resume_id, "job_description_text": "Python and FastAPI required."},
            headers=user["headers"],
        )

    db.rollback()
    assert db.query(JobDescription).count() == 0


def test_pdf_escapes_markup_and_handles_unicode():
    data = {
        "id": "abc123",
        "job_title": "<b>Engineer</b> & Co",
        "overall_score": 70.0,
        "matching_skills": ["Python & SQL", "<script>"],
        "prioritized_skill_gaps": [
            {
                "skill": "Résumé <Testing>",
                "category": "tool",
                "priority": "high",
                "required_or_preferred": "required",
                "reason": "a < b & c > d",
                "action": "Add <tag> & retry",
            }
        ],
    }
    pdf = generate_analysis_pdf_report(analysis_data=data, candidate_name="Ana Señora")
    assert pdf.startswith(b"%PDF-")
    assert len(pdf) > 2000


def test_database_url_normalization():
    from app.core.config import normalize_database_url

    assert normalize_database_url("postgres://u:p@h/db") == "postgresql+psycopg://u:p@h/db"
    assert normalize_database_url("postgresql://u:p@h/db") == "postgresql+psycopg://u:p@h/db"
    assert normalize_database_url("postgresql+psycopg://u:p@h/db") == "postgresql+psycopg://u:p@h/db"
    assert normalize_database_url("sqlite:///./hirelens.db") == "sqlite:///./hirelens.db"


def test_correct_password_is_not_blocked_by_wrong_ones(client, create_test_user):
    """A throttled account must still accept its real password."""
    create_test_user(email="natshare@example.com", password="CorrectPassword123!")

    for _ in range(8):
        client.post(
            "/api/v1/auth/login",
            data={"username": "natshare@example.com", "password": "wrong-password"},
        )

    good = client.post(
        "/api/v1/auth/login",
        data={"username": "natshare@example.com", "password": "CorrectPassword123!"},
    )
    assert good.status_code == 200, good.text


def test_wrong_password_on_one_account_does_not_block_another(client, create_test_user):
    create_test_user(email="first@example.com", password="FirstPassword123!")
    create_test_user(email="second@example.com", password="SecondPassword123!")

    for _ in range(8):
        client.post(
            "/api/v1/auth/login",
            data={"username": "first@example.com", "password": "nope-nope"},
        )

    other = client.post(
        "/api/v1/auth/login",
        data={"username": "second@example.com", "password": "SecondPassword123!"},
    )
    assert other.status_code == 200, other.text
