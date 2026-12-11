from scoring import analyze_resume, extract_skills, tfidf_similarity


def test_extract_skills_from_resume():
    skills = extract_skills(
        "Python developer experienced with Django, REST APIs, SQL, Docker, and AWS."
    )
    assert {"python", "django", "rest api", "sql", "docker", "aws"} <= skills


def test_missing_skills_are_reported():
    result = analyze_resume(
        "Python developer with SQL and Docker experience.",
        "We need a Python, Django, React, SQL, and Docker developer.",
    )
    assert "django" in result["weaknesses"]
    assert "react" in result["weaknesses"]
    assert "python" in result["strengths"]


def test_tfidf_similarity_is_higher_for_matching_text():
    matching = tfidf_similarity(
        "Python developer with Django, SQL, Docker, and REST APIs.",
        "Python Django developer needs SQL Docker and REST API experience.",
    )
    unrelated = tfidf_similarity(
        "Photographer skilled in lighting and portrait editing.",
        "Python Django developer needs SQL Docker and REST API experience.",
    )
    assert matching > unrelated


def test_profile_only_score_is_not_a_full_ats_match():
    result = analyze_resume(
        "Software engineer with Python, Django, SQL, Docker, AWS, React, JavaScript, Git, HTML, CSS.",
        "",
    )
    assert result["ats_score"] <= 75
    assert "job description" in result["summary"].lower()


def test_job_description_without_known_skills_has_clear_summary():
    result = analyze_resume(
        "Python engineer with Django, SQL, Docker.",
        "Looking for a platform specialist who can manage releases.",
    )
    assert "19 of 0" not in result["summary"]
    assert "No known skill list" in result["summary"]
    assert "score_breakdown" in result


def test_suitable_roles_and_improvements_are_role_specific():
    result = analyze_resume(
        "Python, Django, SQL, Docker, AWS, Git.",
        "We need a backend Python Django SQL developer.",
    )
    assert "Backend Developer" in result["suitable_roles"]
    assert result["suggestions"]
    assert any("Backend Developer" in suggestion for suggestion in result["suggestions"])


def test_partial_match_never_returns_a_perfect_score():
    result = analyze_resume(
        "Python engineer with Django, SQL, Docker, AWS, Git.",
        "We need a backend developer with Python, Django, SQL, Kubernetes, REST APIs.",
    )
    assert result["ats_score"] < 100


def test_analysis_has_expected_output_shape():
    result = analyze_resume(
        "Data analyst skilled in Python, pandas, SQL, Excel, and Tableau.",
        "Looking for a data analyst with Python, SQL, Tableau, and Power BI.",
    )
    assert set(result) == {
        "ats_score",
        "summary",
        "strengths",
        "weaknesses",
        "missing_keywords",
        "suggestions",
        "suitable_roles",
        "score_breakdown",
    }
    assert 0 <= result["ats_score"] <= 100


if __name__ == "__main__":
    test_extract_skills_from_resume()
    test_missing_skills_are_reported()
    test_tfidf_similarity_is_higher_for_matching_text()
    test_profile_only_score_is_not_a_full_ats_match()
    test_job_description_without_known_skills_has_clear_summary()
    test_suitable_roles_and_improvements_are_role_specific()
    test_partial_match_never_returns_a_perfect_score()
    test_analysis_has_expected_output_shape()
    print("All local scoring tests passed.")
