import pytest

from app.utils.health_scorer import HealthScorer


def test_perfect_health_score():
    result = HealthScorer.calculate_score(
        True, True, True, True, True, 5, 1
    )
    assert result["health_score"] == 100
    assert result["grade"] == "A+"


def test_zero_health_score():
    result = HealthScorer.calculate_score(
        False, False, False, False, False, 0, 365
    )
    assert result["health_score"] == 0
    assert result["grade"] == "F"


def test_moderate_health_score():
    result = HealthScorer.calculate_score(
        True, False, True, False, False, 1, 0
    )
    assert result["health_score"] == 64
    assert result["grade"] == "C"


def test_negative_contributors():
    with pytest.raises(ValueError):
        HealthScorer.calculate_score(
            True, True, True, True, True, -1, 5
        )


def test_negative_commit_days():
    with pytest.raises(ValueError):
        HealthScorer.calculate_score(
            True, True, True, True, True, 5, -10
        )


def test_missing_readme():
    result = HealthScorer.calculate_score(
        False, True, True, True, True, 5, 1
    )
    assert result["score_breakdown"]["documentation"] == 0


def test_missing_license():
    result = HealthScorer.calculate_score(
        True, False, True, True, True, 5, 1
    )
    assert result["score_breakdown"]["license"] == 0


def test_inactive_repository():
    result = HealthScorer.calculate_score(
        True, True, True, True, True, 5, 200
    )
    assert result["score_breakdown"]["activity"] == 0


def test_recommendations_generated():
    result = HealthScorer.calculate_score(
        False, False, False, False, False, 1, 200
    )
    assert len(result["recommendations"]) > 0


def test_score_breakdown_total():
    result = HealthScorer.calculate_score(
        True, True, False, True, False, 3, 10
    )
    assert sum(result["score_breakdown"].values()) == result["health_score"]
