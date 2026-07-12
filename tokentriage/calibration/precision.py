from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CalibrationPoint:
    threshold: float
    accepted: int
    correct: int
    precision: float
    coverage: float
    false_accepts_per_1000: float


def precision_coverage_curve(
    scored_correctness: list[tuple[float, bool]],
) -> tuple[CalibrationPoint, ...]:
    if not scored_correctness:
        return ()
    total = len(scored_correctness)
    thresholds = sorted({score for score, _ in scored_correctness}, reverse=True)
    points: list[CalibrationPoint] = []
    for threshold in thresholds:
        accepted_rows = [correct for score, correct in scored_correctness if score >= threshold]
        accepted = len(accepted_rows)
        correct = sum(accepted_rows)
        false_accepts = accepted - correct
        points.append(
            CalibrationPoint(
                threshold=threshold,
                accepted=accepted,
                correct=correct,
                precision=correct / accepted if accepted else 1.0,
                coverage=accepted / total,
                false_accepts_per_1000=false_accepts / accepted * 1000 if accepted else 0.0,
            )
        )
    return tuple(points)


def threshold_for_precision(
    scored_correctness: list[tuple[float, bool]], target_precision: float
) -> CalibrationPoint | None:
    eligible = [
        point
        for point in precision_coverage_curve(scored_correctness)
        if point.precision >= target_precision
    ]
    return max(eligible, key=lambda point: (point.coverage, point.threshold), default=None)
