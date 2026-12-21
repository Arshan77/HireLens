import re
from typing import Dict, List, Set, Tuple

from app.services.skill_taxonomy import SKILL_TAXONOMY

# Aliases that are also common English words or names: match case-sensitively.
# Value is the regex body (compiled without IGNORECASE).
CASE_SENSITIVE_ALIASES: Dict[str, str] = {
    "c": r"C",
    "go": r"(?:golang|go\s+language|go\s+developer|go\s+backend|Go|GO)",
    "react": r"(?:React|REACT)",
    "node": r"(?:Node|NODE)",
    "rest": r"REST",
    "restful": r"(?:RESTful|RESTFUL)",
    "express": r"(?:Express|EXPRESS)",
    "spring": r"Spring(?!\s+\d{4})",
    "flask": r"Flask",
    "swift": r"(?:Swift|SWIFT)",
    "rust": r"(?:Rust|RUST)",
    "oracle": r"(?:Oracle|ORACLE)",
    "spark": r"(?:Spark|SPARK)",
    "excel": r"(?:Excel|EXCEL)",
    "notion": r"Notion",
    "slack": r"Slack",
    "helm": r"Helm",
    "sentry": r"Sentry",
}

# Short aliases that are safe case-insensitively because of strict boundaries.
SHORT_CI_ALIASES = {"py", "ts", "js"}


def _build_extraction_patterns() -> List[Tuple[str, str, re.Pattern]]:
    """
    Build compiled regex search patterns for each (canonical, alias) pair.
    Sorted by alias length descending so longer/multi-word phrases match first.
    """
    all_pairs = []
    for canonical, aliases in SKILL_TAXONOMY.items():
        for alias in aliases:
            all_pairs.append((canonical, alias))

    all_pairs.sort(key=lambda x: len(x[1]), reverse=True)

    patterns = []
    for canonical, alias in all_pairs:
        key = alias.lower()
        boundary = r"(?<![a-zA-Z0-9_#+])"
        end_boundary = r"(?![a-zA-Z0-9_#+])"

        if key in CASE_SENSITIVE_ALIASES:
            compiled = re.compile(boundary + CASE_SENSITIVE_ALIASES[key] + end_boundary)
        elif key in SHORT_CI_ALIASES:
            compiled = re.compile(boundary + re.escape(alias) + end_boundary, re.IGNORECASE)
        else:
            compiled = re.compile(boundary + re.escape(alias) + end_boundary, re.IGNORECASE)

        patterns.append((canonical, alias, compiled))

    return patterns

# Cached compiled extraction patterns
COMPILED_PATTERNS = _build_extraction_patterns()

def extract_skills_with_metadata(text: str) -> Tuple[List[str], Dict[str, str]]:
    """
    Extract skills from raw text using boundary-aware regex taxonomy matching.

    Returns:
        Tuple[
            sorted_unique_canonical_skills: List[str],
            alias_mapping: Dict[canonical_skill, matched_alias_str]
        ]
    """
    if not text:
        return [], {}

    found_skills: Set[str] = set()
    alias_map: Dict[str, str] = {}

    for canonical, _alias, pattern in COMPILED_PATTERNS:
        match = pattern.search(text)
        if match:
            found_skills.add(canonical)
            if canonical not in alias_map:
                alias_map[canonical] = match.group(0)

    sorted_skills = sorted(list(found_skills))
    return sorted_skills, alias_map

def extract_skills(text: str) -> List[str]:
    """
    Extract sorted list of unique canonical skills present in text.
    """
    skills, _ = extract_skills_with_metadata(text)
    return skills
