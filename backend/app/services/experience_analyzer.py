import re
from datetime import datetime, timezone
from typing import Optional

from app.schemas.analysis import ExperienceAlignment
from app.services.section_parser import parse_resume_sections

FRESHER_PATTERNS = re.compile(
    r"(?:freshers?\s+welcome|entry\s+level|0\s*-\s*1\s*years?|no\s+experience\s+required)",
    re.IGNORECASE,
)

JD_EXP_PATTERNS = [
    re.compile(r"(\d+)\+?\s*(?:-\s*\d+\s*)?(?:years?|yrs?)(?:\s+of)?\s+experience", re.IGNORECASE),
    re.compile(r"minimum\s+(\d+)\s*(?:years?|yrs?)", re.IGNORECASE),
    re.compile(r"(\d+)\+?\s*(?:years?|yrs?)\s+required", re.IGNORECASE),
    re.compile(r"(\d+)\+?\s*(?:years?|yrs?)\s+in", re.IGNORECASE),
]

RESUME_EXP_PATTERNS = [
    re.compile(r"(\d+)\+?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:relevant\s+|professional\s+|hands-on\s+)?experience", re.IGNORECASE),
    re.compile(r"(\d+)\+?\s*(?:years?|yrs?)\s+in\s+software", re.IGNORECASE),
    re.compile(r"(\d+)\+?\s*yrs?\s+exp", re.IGNORECASE),
]

_MONTHS = r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?,?\s+"
_DATE_RANGE = re.compile(
    r"(?:\b" + _MONTHS + r")?(?P<start>19\d{2}|20\d{2})\s*(?:-|\u2013|\u2014|to)\s*"
    r"(?:(?:\b" + _MONTHS + r")?(?P<end>19\d{2}|20\d{2})|(?P<present>present|current|now|ongoing))\b",
    re.IGNORECASE,
)
# Single "Month Year - Present" or "Month Year - Month Year" ranges carry month precision
_MONTH_RANGE = re.compile(
    r"\b(?P<sm>jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?,?\s+(?P<sy>19\d{2}|20\d{2})"
    r"\s*(?:-|\u2013|\u2014|to)\s*"
    r"(?:(?P<em>jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?,?\s+(?P<ey>19\d{2}|20\d{2})|(?P<present>present|current|now|ongoing))\b",
    re.IGNORECASE,
)
_MONTH_NUM = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
              "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}


def extract_required_years(jd_text: str) -> Optional[float]:
    """Extract required years of experience from job description."""
    if not jd_text:
        return None

    if FRESHER_PATTERNS.search(jd_text):
        return 0.0

    for pattern in JD_EXP_PATTERNS:
        match = pattern.search(jd_text)
        if match:
            try:
                return float(match.group(1))
            except ValueError:
                pass
    return None


def _range_years(start_y: int, end_y: int, start_m: Optional[int], end_m: Optional[int]) -> float:
    if start_m and end_m:
        return max(0.0, (end_y - start_y) + (end_m - start_m) / 12.0)
    return float(max(0, end_y - start_y))


def extract_candidate_years(resume_text: str) -> Optional[float]:
    """
    Extract estimated years of experience from candidate resume.

    Prefers explicit statements ("3 years of experience"), then falls back to
    date ranges found in the work-experience section only (education/project
    ranges are ignored). Overlapping ranges are merged so total tenure is not
    double counted.
    """
    if not resume_text:
        return None

    for pattern in RESUME_EXP_PATTERNS:
        match = pattern.search(resume_text)
        if match:
            try:
                return float(match.group(1))
            except ValueError:
                pass

    sections = parse_resume_sections(resume_text)
    scope = sections.experience or resume_text
    now = datetime.now(timezone.utc)
    current_year = now.year

    intervals = []
    consumed_spans = []
    for m in _MONTH_RANGE.finditer(scope):
        sy, ey = int(m.group("sy")), int(m.group("ey") or current_year)
        sm = _MONTH_NUM[m.group("sm").lower()[:3]]
        em = _MONTH_NUM[m.group("em").lower()[:3]] if m.group("em") else now.month
        if m.group("present"):
            ey = current_year
        start = sy + (sm - 1) / 12.0
        end = ey + (em - 1) / 12.0
        if 0 < end - start <= 50:
            intervals.append((start, end))
        consumed_spans.append(m.span())

    for m in _DATE_RANGE.finditer(scope):
        if any(s <= m.start() < e for s, e in consumed_spans):
            continue
        sy = int(m.group("start"))
        ey = current_year if m.group("present") else int(m.group("end"))
        start, end = float(sy), float(ey)
        if 0 < end - start <= 50:
            intervals.append((start, end))

    if not intervals:
        return None

    intervals.sort()
    merged = [list(intervals[0])]
    for start, end in intervals[1:]:
        if start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])

    total = sum(end - start for start, end in merged)
    if total <= 0:
        return None
    return round(total, 1)


def evaluate_experience_alignment(
    resume_text: str, job_description_text: str
) -> ExperienceAlignment:
    """Deterministically evaluate candidate experience alignment against job description requirements."""
    req_years = extract_required_years(job_description_text)
    cand_years = extract_candidate_years(resume_text)

    # 1. Fresher / Entry Level
    if req_years == 0.0:
        cand_val = cand_years if cand_years is not None else 0.0
        return ExperienceAlignment(
            required_years=0.0,
            candidate_years=cand_val,
            score=100.0,
            status="aligned",
            explanation="Position is suitable for entry-level candidates/freshers.",
        )

    # 2. Required years extracted
    if req_years is not None:
        if cand_years is not None:
            if cand_years >= req_years:
                status_str = "aligned" if cand_years == req_years else "exceeds_requirement"
                return ExperienceAlignment(
                    required_years=req_years,
                    candidate_years=cand_years,
                    score=100.0,
                    status=status_str,
                    explanation=f"Candidate experience ({cand_years} yrs) meets or exceeds requirement ({req_years} yrs).",
                )
            pct = round((cand_years / req_years) * 100.0, 1)
            return ExperienceAlignment(
                required_years=req_years,
                candidate_years=cand_years,
                score=pct,
                status="below_requirement",
                explanation=f"Candidate experience ({cand_years} yrs) is below requirement ({req_years} yrs).",
            )
        return ExperienceAlignment(
            required_years=req_years,
            candidate_years=None,
            score=75.0,
            status="unknown",
            explanation=f"Job requires {req_years} yrs experience, but candidate experience could not be confidently calculated from resume text.",
        )

    # 3. Required years not extracted
    cand_val = cand_years if cand_years is not None else None
    return ExperienceAlignment(
        required_years=None,
        candidate_years=cand_val,
        score=75.0,
        status="unknown",
        explanation="Experience requirement could not be confidently extracted from job description text.",
    )
