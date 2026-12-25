Compare point-estimate thresholding, a fixed conservative margin, and posterior-interval gating on labelled synthetic hazard scenarios. Vary prior misspecification, observation noise, sample count, threshold proximity, and distribution shift. Report false-allow, false-block, verification, intervention, coverage, and calibration metrics. Current status: scalar conjugate update and unit tests implemented; no calibrated safety claim.

## Added diagnostic

`empirical_interval_coverage` now reports held-out interval coverage, a Wilson 95% interval for the coverage proportion, mean interval width, and lower/upper miss counts. It is a descriptive frequentist diagnostic; it does not establish posterior calibration or a safety guarantee. The diagnostic must be run on a frozen held-out set, with the prior and observation model fixed before evaluation.


## Executed coverage experiment

`run_coverage_experiment.py` evaluates nominal 95% scalar posterior intervals across 30 deterministic seeds under three prior configurations: correctly centered broad prior, mildly misspecified broad prior, and overconfident misspecified prior. Each case observes eight noisy measurements from a fixed synthetic scalar parameter. The runner reports empirical coverage, Wilson intervals, interval width, miss direction, and ALLOW/VERIFY/BLOCK rates against a fixed action limit. It also reports the false-ALLOW rate when the known synthetic parameter exceeds that limit. CI executes the experiment and archives the JSON output. The results quantify behavior under this declared Normal--Normal data-generating process only; they do not validate operational calibration or safety.
