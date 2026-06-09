"""Overall score: weighted average + grade mapping."""


def compute_overall(scores: dict[str, float], weights: dict[str, float]) -> tuple[float, str]:
    overall = sum(scores.get(k, 0) * weights.get(k, 0) for k in weights)

    if overall >= 90:
        grade = "A"
    elif overall >= 75:
        grade = "B"
    elif overall >= 60:
        grade = "C"
    elif overall >= 40:
        grade = "D"
    else:
        grade = "F"

    return round(overall, 2), grade
