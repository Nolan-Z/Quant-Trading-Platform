from dataclasses import dataclass


@dataclass
class ScoringResult:
    score: float  # 0-100
    detail: dict
    reason: str
