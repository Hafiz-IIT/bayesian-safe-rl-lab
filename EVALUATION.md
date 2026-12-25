Compare point-estimate thresholding, a fixed conservative margin, and posterior-interval gating on labelled synthetic hazard scenarios. Vary prior misspecification, observation noise, sample count, threshold proximity, and distribution shift. Report false-allow, false-block, verification, intervention, coverage, and calibration metrics. Current status: scalar conjugate update and unit tests implemented; no calibrated safety claim.

## Added diagnostic

`empirical_interval_coverage` now reports held-out interval coverage, a Wilson 95% interval for the coverage proportion, mean interval width, and lower/upper miss counts. It is a descriptive frequentist diagnostic; it does not establish posterior calibration or a safety guarantee. The diagnostic must be run on a frozen held-out set, with the prior and observation model fixed before evaluation.
