# Roadmap

## Completed in the current scalar prototype
- [x] Normal–Normal conjugate posterior update with known observation variance
- [x] Numerically stable posterior update weights and finite-value validation
- [x] Credible-interval construction and conservative ALLOW / VERIFY / BLOCK rule
- [x] Held-out empirical coverage, Wilson intervals, interval-width and miss-direction diagnostics
- [x] Common-random-number prior comparisons
- [x] Prior-misspecification, threshold-position and observation-noise experiments
- [x] Deterministic unit tests and CI experiment artifact

## Remaining research work
1. Add non-Gaussian likelihoods and heavy-tailed/contaminated observation models.
2. Evaluate sequentially changing hazards and nonstationary dynamics rather than a fixed scalar truth.
3. Compare posterior intervals against point-estimate, fixed-margin and calibrated frequentist baselines on identical held-out draws.
4. Add prior-predictive checks and pre-registered prior sensitivity ranges.
5. Evaluate out-of-distribution shifts and report calibration conditional on shift severity.
6. Independently reproduce the experiments and verify manuscript tables against raw outputs.

The current repository is a scalar uncertainty-gating experiment, not a reinforcement-learning algorithm, operationally calibrated risk model, formal safety certificate, or deployment-ready controller. Stronger claims require the above experiments and independent review.
