"""Empirical diagnostics for scalar posterior credible intervals.

These are descriptive frequentist checks on a supplied evaluation set; they
do not prove Bayesian calibration or safety.
"""
from __future__ import annotations

import math
from typing import Any

from uncertainty_gate import GaussianPosterior, _finite


def wilson_interval(successes: int, trials: int, z_score: float = 1.96) -> tuple[float, float]:
    if isinstance(successes, bool) or not isinstance(successes, int):
        raise ValueError("successes must be an integer")
    if isinstance(trials, bool) or not isinstance(trials, int) or trials < 1:
        raise ValueError("trials must be a positive integer")
    if successes < 0 or successes > trials:
        raise ValueError("successes must be between zero and trials")
    z = _finite("z_score", z_score)
    if z <= 0:
        raise ValueError("z_score must be positive")
    p = successes / trials
    z2 = z * z
    denominator = 1.0 + z2 / trials
    center = (p + z2 / (2.0 * trials)) / denominator
    radius = z * math.sqrt((p * (1.0 - p) / trials) + z2 / (4.0 * trials * trials)) / denominator
    return max(0.0, center - radius), min(1.0, center + radius)


def empirical_interval_coverage(
    posteriors: list[GaussianPosterior],
    truths: list[float],
    *,
    z_score: float = 1.96,
) -> dict[str, Any]:
    if not isinstance(posteriors, list) or not posteriors:
        raise ValueError("posteriors must be a non-empty list")
    if not isinstance(truths, list) or len(truths) != len(posteriors):
        raise ValueError("truths must be a list matching posteriors")
    if any(not isinstance(item, GaussianPosterior) for item in posteriors):
        raise ValueError("posteriors must contain GaussianPosterior values")
    z = _finite("z_score", z_score)
    if z <= 0:
        raise ValueError("z_score must be positive")
    widths = []
    covered = 0
    below = 0
    above = 0
    for posterior, truth in zip(posteriors, truths):
        truth = _finite("truth", truth)
        radius = z * math.sqrt(posterior.variance)
        lower, upper = posterior.mean - radius, posterior.mean + radius
        if not math.isfinite(lower) or not math.isfinite(upper):
            raise OverflowError("credible interval is not finite")
        widths.append(upper - lower)
        if lower <= truth <= upper:
            covered += 1
        elif truth < lower:
            below += 1
        else:
            above += 1
    lower_ci, upper_ci = wilson_interval(covered, len(posteriors))
    return {
        "n": len(posteriors),
        "covered": covered,
        "empirical_coverage": covered / len(posteriors),
        "coverage_wilson_95": [lower_ci, upper_ci],
        "mean_interval_width": sum(widths) / len(widths),
        "below_interval": below,
        "above_interval": above,
        "z_score": z,
        "interpretation": "Descriptive held-out coverage; not a safety guarantee.",
    }
