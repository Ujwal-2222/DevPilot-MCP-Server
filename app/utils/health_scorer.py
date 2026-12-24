class HealthScorer:

    @staticmethod
    def calculate_score(
        has_readme: bool,
        has_license: bool,
        has_tests: bool,
        has_ci: bool,
        has_contributing: bool,
        contributor_count: int,
        days_since_last_commit: int
    ) -> dict:

        if contributor_count < 0 or days_since_last_commit < 0:
            raise ValueError("Counts and days cannot be negative")

        score = 0
        breakdown = {}
        recommendations = []

        # README evaluation
        breakdown["documentation"] = 20 if has_readme else 0

        if not has_readme:
            recommendations.append(
                "Add a README with installation and usage instructions."
            )

        # License evaluation
        breakdown["license"] = 10 if has_license else 0

        if not has_license:
            recommendations.append(
                "Consider adding an appropriate repository license."
            )

        # Testing infrastructure
        breakdown["testing"] = 20 if has_tests else 0

        if not has_tests:
            recommendations.append(
                "Add automated tests to improve reliability."
            )

        # CI/CD evaluation
        breakdown["ci_cd"] = 15 if has_ci else 0

        if not has_ci:
            recommendations.append(
                "Configure a GitHub Actions workflow."
            )

        # Contribution guidelines
        breakdown["contributing"] = (
            5 if has_contributing else 0
        )

        if not has_contributing:
            recommendations.append(
                "Add a CONTRIBUTING.md file."
            )

        # Contributor evaluation
        if contributor_count >= 5:
            breakdown["contributors"] = 10
        elif contributor_count >= 2:
            breakdown["contributors"] = 7
        elif contributor_count == 1:
            breakdown["contributors"] = 4
        else:
            breakdown["contributors"] = 0

        if contributor_count < 2:
            recommendations.append(
                "Consider inviting additional contributors."
            )

        # Development activity
        if days_since_last_commit <= 7:
            breakdown["activity"] = 20
        elif days_since_last_commit <= 30:
            breakdown["activity"] = 15
        elif days_since_last_commit <= 90:
            breakdown["activity"] = 10
        elif days_since_last_commit <= 180:
            breakdown["activity"] = 5
        else:
            breakdown["activity"] = 0

        if days_since_last_commit > 90:
            recommendations.append(
                "Review whether the project needs maintenance."
            )

        # Calculate final score
        score = sum(breakdown.values())

        if score >= 90:
            grade = "A+"
            assessment = "Excellent"
        elif score >= 80:
            grade = "A"
            assessment = "Very Good"
        elif score >= 70:
            grade = "B"
            assessment = "Good"
        elif score >= 60:
            grade = "C"
            assessment = "Moderate"
        elif score >= 40:
            grade = "D"
            assessment = "Needs Improvement"
        else:
            grade = "F"
            assessment = "Limited Indicators"

        return {
            "health_score": score,
            "maximum_score": 100,
            "grade": grade,
            "assessment": assessment,
            "score_breakdown": breakdown,
            "recommendations": recommendations
        }