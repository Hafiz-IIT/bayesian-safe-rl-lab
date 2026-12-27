# Gaussian Uncertainty Action Gate

A scalar Gaussian-belief prototype that uses posterior uncertainty intervals to choose between ALLOW, VERIFY and BLOCK. It is not a reinforcement-learning implementation.

## Implemented
- Normal–Normal conjugate posterior update with known observation variance
- uncertainty intervals and configurable z-score
- conservative three-way action gate
- held-out coverage diagnostics and Wilson intervals
- common-random-number comparisons across prior configurations
- below/at/above-threshold truth-position sweep
- deterministic demo, experiments and unit tests

## Experiments

1. **Prior-misspecification study:** 30 seeds × 200 cases × three prior configurations at a fixed above-threshold truth, with identical observation draws reused across priors.
2. **Threshold-position study:** 30 seeds × 200 cases × three truth positions (below, exactly at, and above the action limit) × three prior configurations, again with identical draws across priors. Per-seed paired differences are reported against the correctly centered broad prior.

The second study distinguishes unsafe ALLOW decisions from false BLOCK decisions and review burden. Wilson intervals describe binomial sampling uncertainty conditional on the generated cases; they do not establish posterior calibration.

## Decision rule
For predicted interval [μ−r, μ+r] and threshold τ:
- ALLOW if the entire interval is at or below τ
- VERIFY if the interval overlaps τ
- BLOCK if the entire interval is above τ

## Limitations
Scalar Normal–Normal simulation with known observation variance only. It is not operational calibration, a formal safety certificate, a sequential RL algorithm or a robotics deployment. Multi-noise and distribution-shift experiments remain outstanding.
