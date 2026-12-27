# Gaussian Uncertainty Action Gate

A scalar Gaussian-belief prototype that uses posterior uncertainty intervals to choose between ALLOW, VERIFY and BLOCK. It is not a reinforcement-learning implementation.

## Implemented
- Normal–Normal conjugate posterior update with known observation variance
- uncertainty intervals and configurable z-score
- conservative three-way action gate
- held-out coverage diagnostics and Wilson intervals
- deterministic demo, 30-seed prior-misspecification experiment and unit tests

## Completed supplementary experiment

The synthetic 30-seed experiment evaluated 6,000 cases per prior configuration. Empirical 95% interval coverage was 95.55% for the correctly centered broad prior, 94.97% for the mildly misspecified broad prior, and 0% for the overconfident misspecified prior. The latter produced a false-ALLOW rate of 100% in the declared setup. See [CI run 51772459386](https://github.com/Hafiz-IIT/bayesian-safe-rl-lab/actions/runs/51772459386).

## Decision rule
For predicted interval [μ−r, μ+r] and threshold τ:
- ALLOW if the entire interval is at or below τ
- VERIFY if the interval overlaps τ
- BLOCK if the entire interval is above τ

## Limitations
Scalar Normal–Normal simulation with known observation variance only. It is not operational calibration, a formal safety certificate, a sequential RL algorithm or a robotics deployment. The broader multi-noise, threshold-shift and distribution-shift study remains outstanding.
