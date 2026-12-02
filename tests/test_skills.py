from jdmatch.skills import extract_skills


def test_finds_canonical_skills_from_aliases():
    skills = extract_skills("Built APIs in nodejs and Postgres, deployed on k8s.")
    assert {"Node.js", "PostgreSQL", "Kubernetes"} <= skills


def test_java_does_not_match_javascript():
    assert "Java" not in extract_skills("Five years of JavaScript")
    assert "JavaScript" in extract_skills("Five years of JavaScript")


def test_symbols_in_skill_names():
    skills = extract_skills("C# services with a CI/CD pipeline")
    assert {"C#", "CI/CD"} <= skills


def test_common_words_are_not_skills():
    skills = extract_skills("Please express interest; the rest is good to go.")
    assert not skills & {"Express", "REST APIs", "Go"}
