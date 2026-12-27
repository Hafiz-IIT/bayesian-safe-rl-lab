# Gaussian Uncertainty Action Gate

A scalar Gaussian-belief prototype that uses posterior uncertainty intervals to choose between ALLOW, VERIFY and BLOCK. It is not a reinforcement-learning implementation.

## Implemented
- Normal–Normal conjugate posterior update with known observation variance
- uncertainty intervals and configurable z-score
- conservative three-way action gate
- held-out coverage diagnostics and Wilson intervals
- common-random-number comparisons across prior configurations
- below/at/above-threshold truth-position sweep
- observation-noise sensitivity at variances 0.1, 0.25 and 0.5
- deterministic demo, experiments and unit tests

## Experiments

1. **Prior-misspecification study:** 30 seeds × 200 cases × three prior configurations at a fixed above-threshold truth, with identical observation draws reused across priors.
2. **Threshold-position study:** 30 seeds × 200 cases × three truth positions (below, exactly at, and above the action limit) × three prior configurations, again with identical draws across priors. Paired differences use the reference broad prior (mean 0.5, variance 1.0), which is correctly centered only for truth 0.5.
3. **Noise sensitivity:** 30 seeds × 200 cases × three truth positions × three observation variances (0.1, 0.25, 0.5) × three priors, with shared draws across prior configurations.

Across the nine truth/noise combinations, the reference and mildly misspecified broad priors maintained 94.5–95.7% empirical coverage. The overconfident prior had zero coverage at every combination and false-ALLOW rate 100% when the true parameter was above the action limit, at all three noise levels. [Archived CI run 52160440534](https://github.com/Hafiz-IIT/bayesian-safe-rl-lab/actions/runs/52160440534).

## Decision rule
For predicted interval [μ−r, μ+r] and threshold τ:
- ALLOW if the entire interval is at or below τ
- VERIFY if the interval overlaps τ
- BLOCK if the entire interval is above τ

## Limitations
Scalar Normal–Normal simulation with known observation variance only. The reference broad prior is miscentered for truths 0.3 and 0.4. This is not operational calibration, a formal safety certificate, a sequential RL algorithm or a robotics deployment. Other likelihood families, distribution-shift families and point-estimate/fixed-margin baselines remain outstanding.
