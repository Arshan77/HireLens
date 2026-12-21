import re
from typing import Dict, List

from app.services.skill_extractor import extract_skills

# "plus"/"advantage" only signal a preference as "is a plus", "an advantage",
# "a bonus" — not as ordinary prose ("plus you will...").
PREFERRED_KEYWORDS_PATTERN = re.compile(
    r"(?:preferred|nice\s+to\s+have|good\s+to\s+have|bonus|desirable|optional)"
    r"|(?:(?:is|are|would\s+be)\s+an?\s+(?:plus|advantage|bonus))",
    re.IGNORECASE,
)

REQUIRED_KEYWORDS_PATTERN = re.compile(
    r"(?:required|must\s+have|mandatory|should\s+have|strong\s+knowledge|proficiency|qualifications|requirements|essential)",
    re.IGNORECASE,
)

# Inline preference phrase inside a sentence: "Docker is a plus", "Kubernetes a bonus"
_INLINE_PREFERRED = re.compile(
    r"(?:(?:\bis\b|\bare\b|\bare\s+considered\b)\s+)?(?:an?\s+)?(?:plus|advantage|bonus)\b",
    re.IGNORECASE,
)

_CLAUSE_SPLIT = re.compile(r"(?<=[.;,])\s+")


def analyze_job_description_skills(jd_text: str) -> Dict[str, List[str]]:
    """
    Parse Job Description text and categorize extracted skills into:
    - required_skills: Skills required for the role
    - preferred_skills: Skills preferred/nice-to-have for the role

    Fallback Behavior:
    If no contextual preference indicators are detected, all extracted skills default to required_skills.
    """
    if not jd_text or not jd_text.strip():
        return {"required_skills": [], "preferred_skills": []}

    required_blocks: List[str] = []
    preferred_blocks: List[str] = []

    current_mode = "required"  # Default mode

    for line in jd_text.split("\n"):
        stripped = line.strip()
        if not stripped:
            continue

        inline = _INLINE_PREFERRED.search(stripped)
        is_heading = len(stripped) <= 60 and inline is None

        if is_heading and PREFERRED_KEYWORDS_PATTERN.search(stripped):
            current_mode = "preferred"
            preferred_blocks.append(stripped)
            continue
        if is_heading and REQUIRED_KEYWORDS_PATTERN.search(stripped):
            current_mode = "required"
            required_blocks.append(stripped)
            continue

        if inline is not None and current_mode == "required":
            # Sentence with an inline preference: the clause carrying "is a plus" is
            # preferred, the other clauses stay required.
            for clause in _CLAUSE_SPLIT.split(stripped):
                if _INLINE_PREFERRED.search(clause):
                    preferred_blocks.append(clause)
                else:
                    required_blocks.append(clause)
            continue

        if current_mode == "preferred":
            preferred_blocks.append(stripped)
        else:
            required_blocks.append(stripped)

    required_text = "\n".join(required_blocks)
    preferred_text = "\n".join(preferred_blocks)

    req_skills = set(extract_skills(required_text))
    pref_skills = set(extract_skills(preferred_text))

    # Required wins over preferred if a skill appears in both
    pref_skills = pref_skills - req_skills

    # Fallback: no split occurred, treat all skills as required
    if not req_skills and not pref_skills:
        all_skills = extract_skills(jd_text)
        return {"required_skills": all_skills, "preferred_skills": []}

    return {
        "required_skills": sorted(list(req_skills)),
        "preferred_skills": sorted(list(pref_skills)),
    }
