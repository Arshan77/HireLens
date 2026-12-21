import re
from typing import Dict, List, Optional, Tuple

from app.schemas.analysis import EducationAlignment

DEGREE_LEVELS: Dict[int, str] = {
    3: "Doctorate / PhD",
    2: "Master's Degree",
    1: "Bachelor's Degree",
}

# Abbreviations are case-sensitive and dotted forms require the dot, so common
# words like "me", "be", "ms excel" or "Scrum Master" are not read as degrees.
_DOCTORATE = re.compile(r"\b(?:Ph\.?\s?D\.?|Doctorate|Doctoral)\b", re.IGNORECASE)
_MASTERS = re.compile(
    r"(?:\b(?:M\.?Tech|MTech|M\.Sc|MSc|MCA)\b)"
    r"|(?:\bM\.\s?E\.?\b)"
    r"|(?:\bM\.\s?S\.?\b)"
    r"|(?:\bMS\s+(?:in|degree)\b)"
    r"|(?:\b(?:Master(?:'s|\u2019s)?|Masters)\s+(?:of|in|degree)\b)",
    re.IGNORECASE,
)
_MASTERS_CASE_SENSITIVE = re.compile(r"\bM\.\s?E\.?\b|\bM\.\s?S\.?\b|\bMS\s+(?:in|degree)\b")
_BACHELORS = re.compile(
    r"(?:\b(?:B\.?Tech|BTech|B\.Sc|BSc|BCA)\b)"
    r"|(?:\bB\.\s?E\.?\b)"
    r"|(?:\bB\.\s?S\.?\b)"
    r"|(?:\bB\.\s?A\.?\b)"
    r"|(?:\bBS\s+(?:in|degree)\b)"
    r"|(?:\bBA\s+(?:in|degree)\b)"
    r"|(?:\b(?:Bachelor(?:'s|\u2019s)?|Bachelors)\s+(?:of|in|degree)\b)",
    re.IGNORECASE,
)
_BACHELORS_CASE_SENSITIVE = re.compile(
    r"\bB\.\s?E\.?\b|\bB\.\s?S\.?\b|\bB\.\s?A\.?\b|\bBS\s+(?:in|degree)\b|\bBA\s+(?:in|degree)\b"
)

# (rank, case-sensitive pattern or None, case-insensitive pattern or None)
DEGREE_PATTERNS: List[Tuple[int, Optional[re.Pattern], Optional[re.Pattern]]] = [
    (3, None, _DOCTORATE),
    (2, _MASTERS_CASE_SENSITIVE, _MASTERS),
    (1, _BACHELORS_CASE_SENSITIVE, _BACHELORS),
]


def extract_degree_level(text: str) -> Optional[Tuple[int, str]]:
    """
    Extract highest degree level detected in text.
    Returns Tuple[rank: int, canonical_degree_name: str] or None.
    """
    if not text:
        return None

    highest_rank = 0
    for rank, cs_pattern, ci_pattern in DEGREE_PATTERNS:
        matched = (cs_pattern is not None and cs_pattern.search(text)) or (
            ci_pattern is not None and ci_pattern.search(text)
        )
        if matched and rank > highest_rank:
            highest_rank = rank

    if highest_rank:
        return highest_rank, DEGREE_LEVELS[highest_rank]
    return None


def evaluate_education_alignment(
    resume_text: str, job_description_text: str
) -> EducationAlignment:
    """Evaluate education alignment between candidate resume and job description."""
    req_tuple = extract_degree_level(job_description_text)
    cand_tuple = extract_degree_level(resume_text)

    req_degree = req_tuple[1] if req_tuple else None
    cand_degree = cand_tuple[1] if cand_tuple else None

    if req_tuple and cand_tuple:
        req_rank = req_tuple[0]
        cand_rank = cand_tuple[0]

        if cand_rank >= req_rank:
            return EducationAlignment(
                required_degree=req_degree,
                candidate_degree=cand_degree,
                score=100.0,
                status="aligned",
                explanation=f"Candidate degree ({cand_degree}) satisfies requirement ({req_degree}).",
            )
        return EducationAlignment(
            required_degree=req_degree,
            candidate_degree=cand_degree,
            score=50.0,
            status="below_requirement",
            explanation=f"Candidate degree ({cand_degree}) is below required level ({req_degree}).",
        )

    if req_degree and not cand_degree:
        return EducationAlignment(
            required_degree=req_degree,
            candidate_degree=None,
            score=75.0,
            status="unknown",
            explanation=f"Job requires {req_degree}, but candidate degree was not explicitly detected in resume.",
        )

    if cand_degree and not req_degree:
        return EducationAlignment(
            required_degree=None,
            candidate_degree=cand_degree,
            score=100.0,
            status="aligned",
            explanation=f"Candidate holds {cand_degree}; job description specified no explicit degree requirement.",
        )

    return EducationAlignment(
        required_degree=None,
        candidate_degree=None,
        score=75.0,
        status="unknown",
        explanation="Education requirement and candidate degree not explicitly detected in text.",
    )
