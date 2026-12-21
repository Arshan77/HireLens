from datetime import datetime, timezone

from app.services.education_analyzer import extract_degree_level
from app.services.experience_analyzer import extract_candidate_years
from app.services.jd_analyzer import analyze_job_description_skills
from app.services.skill_extractor import extract_skills
from app.services.skill_taxonomy import SKILL_CATEGORIES, SKILL_TAXONOMY


def test_taxonomy_every_skill_has_category():
    assert set(SKILL_TAXONOMY) == set(SKILL_CATEGORIES)
    assert len(SKILL_TAXONOMY) >= 150


def test_taxonomy_no_duplicate_aliases():
    seen = {}
    for canonical, aliases in SKILL_TAXONOMY.items():
        for alias in aliases:
            key = alias.lower()
            assert key not in seen, f"alias {alias!r} in {canonical} and {seen[key]}"
            seen[key] = canonical


def test_no_false_positive_common_english_words():
    text = "We will review next steps; node of graph; rest of the team; express delivery; spring sale; flask of water."
    assert extract_skills(text) == []


def test_real_skills_still_extracted():
    text = "Strong in Go, Python, Node.js, Express, REST API, Next.js, Spring Boot, Tailwind CSS, React."
    skills = extract_skills(text)
    for expected in ["Go", "Python", "Node.js", "Express.js", "REST API", "Next.js", "Spring Boot", "Tailwind CSS", "React"]:
        assert expected in skills


def test_new_taxonomy_entries_extracted():
    text = "Worked with Terraform, Kafka, LangChain, Docker Compose, Power BI, Playwright, and TypeScript."
    skills = extract_skills(text)
    for expected in ["Terraform", "Apache Kafka", "LangChain", "Docker Compose", "Power BI", "Playwright", "TypeScript"]:
        assert expected in skills


def test_degree_no_false_positive_pronouns():
    assert extract_degree_level("I will be responsible for the team. Please email me.") is None
    assert extract_degree_level("Scrum Master with MS Excel skills") is None


def test_degree_real_degrees():
    assert extract_degree_level("BS in CS, MS in AI") == (2, "Master's Degree")
    assert extract_degree_level("B.E. Computer Engineering") == (1, "Bachelor's Degree")
    assert extract_degree_level("Master of Science in Computer Science") == (2, "Master's Degree")
    assert extract_degree_level("Ph.D. in Machine Learning") == (3, "Doctorate / PhD")


def test_experience_uses_current_year():
    current_year = datetime.now(timezone.utc).year
    years = extract_candidate_years("Software Engineer 2022 - Present")
    assert years == float(current_year - 2022)


def test_experience_ignores_education_ranges():
    resume = "EXPERIENCE\nBackend Developer Intern | Jun 2025 - Jun 2026\nEDUCATION\nBachelor of Engineering | 2022 - 2026"
    assert extract_candidate_years(resume) == 1.0


def test_experience_merges_overlapping_ranges():
    resume = "EXPERIENCE\nDev 2021 - 2023\nEngineer 2022 - 2025"
    assert extract_candidate_years(resume) == 4.0


def test_jd_plus_does_not_flip_whole_line():
    result = analyze_job_description_skills("Python required. Plus you will work with Docker and Kubernetes.")
    assert result["required_skills"] == ["Python"]
    assert result["preferred_skills"] == ["Docker", "Kubernetes"]


def test_jd_inline_is_a_plus():
    result = analyze_job_description_skills("Must have Python and SQL, Kubernetes a bonus.")
    assert result["required_skills"] == ["Python", "SQL"]
    assert result["preferred_skills"] == ["Kubernetes"]
