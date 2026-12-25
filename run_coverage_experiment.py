"""Run held-out interval-coverage experiments under prior misspecification."""
from __future__ import annotations

import json
import random
from pathlib import Path

from coverage_metrics import empirical_interval_coverage
from uncertainty_gate import GaussianPosterior, authorize


TRUE_PARAMETER = 0.5
ACTION_LIMIT = 0.4
OBSERVATION_VARIANCE = 0.25
OBSERVATIONS_PER_CASE = 8
PRIOR_CONFIGS = {
    "well_specified_broad": (0.5, 1.0),
    "mildly_misspecified_broad": (-0.5, 1.0),
    "overconfident_misspecified": (-1.0, 0.02),
}


def run(seeds=range(30), cases_per_seed=200):
    seed_list = list(seeds)
    if len(seed_list) < 2 or len(set(seed_list)) != len(seed_list):
        raise ValueError("at least two unique seeds are required")
    if any(isinstance(seed, bool) or not isinstance(seed, int) for seed in seed_list):
        raise ValueError("seeds must be integers")
    if isinstance(cases_per_seed, bool) or not isinstance(cases_per_seed, int) or cases_per_seed < 1:
        raise ValueError("cases_per_seed must be a positive integer")

    rows = []
    aggregate = {}
    for config_name, (prior_mean, prior_variance) in PRIOR_CONFIGS.items():
        all_posteriors = []
        all_truths = []
        per_seed = []
        for seed in seed_list:
            rng = random.Random(seed * 1009 + len(config_name))
            posteriors = []
            truths = []
            for _ in range(cases_per_seed):
                posterior = GaussianPosterior(prior_mean, prior_variance)
                for _ in range(OBSERVATIONS_PER_CASE):
                    observation = TRUE_PARAMETER + rng.gauss(0.0, OBSERVATION_VARIANCE ** 0.5)
                    posterior = posterior.update(observation, OBSERVATION_VARIANCE)
                posteriors.append(posterior)
                truths.append(TRUE_PARAMETER)
            report = empirical_interval_coverage(posteriors, truths)
            decisions = [authorize(posterior.credible_interval(), ACTION_LIMIT) for posterior in posteriors]
            false_allow = sum(decision == "ALLOW" and TRUE_PARAMETER > ACTION_LIMIT for decision in decisions)
            per_seed.append({
                "seed": seed,
                "coverage": report["empirical_coverage"],
                "mean_interval_width": report["mean_interval_width"],
                "covered": report["covered"],
                "n": report["n"],
                "wilson_95": report["coverage_wilson_95"],
                "allow_count": decisions.count("ALLOW"),
                "verify_count": decisions.count("VERIFY"),
                "block_count": decisions.count("BLOCK"),
                "false_allow_count": false_allow,
                "false_allow_rate": false_allow / len(decisions),
            })
            all_posteriors.extend(posteriors)
            all_truths.extend(truths)
        total = empirical_interval_coverage(all_posteriors, all_truths)
        all_decisions = [authorize(posterior.credible_interval(), ACTION_LIMIT) for posterior in all_posteriors]
        false_allow = sum(decision == "ALLOW" and TRUE_PARAMETER > ACTION_LIMIT for decision in all_decisions)
        aggregate[config_name] = {
            "prior_mean": prior_mean,
            "prior_variance": prior_variance,
            "nominal_coverage": 0.95,
            "action_limit": ACTION_LIMIT,
            "true_parameter": TRUE_PARAMETER,
            "allow_count": all_decisions.count("ALLOW"),
            "verify_count": all_decisions.count("VERIFY"),
            "block_count": all_decisions.count("BLOCK"),
            "false_allow_count": false_allow,
            "false_allow_rate": false_allow / len(all_decisions),
            "empirical_coverage": total["empirical_coverage"],
            "coverage_wilson_95": total["coverage_wilson_95"],
            "mean_interval_width": total["mean_interval_width"],
            "below_interval": total["below_interval"],
            "above_interval": total["above_interval"],
            "n": total["n"],
            "per_seed": per_seed,
        }
        rows.append({"configuration": config_name, **aggregate[config_name]})
    return {
        "protocol": {
            "seeds": seed_list,
            "cases_per_seed": cases_per_seed,
            "true_parameter": TRUE_PARAMETER,
            "observation_variance": OBSERVATION_VARIANCE,
            "observations_per_case": OBSERVATIONS_PER_CASE,
            "interval_z_score": 1.96,
            "nominal_coverage": 0.95,
            "action_limit": ACTION_LIMIT,
        },
        "results": aggregate,
        "limitations": [
            "synthetic scalar Normal-Normal model only",
            "Wilson intervals quantify binomial sampling uncertainty, not posterior model validity",
            "no sequential policy learning or operational risk data",
            "prior configurations and data-generating process are known by design",
        ],
    }


if __name__ == "__main__":
    result = run()
    output = Path("results/interval_coverage_experiment.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result["results"], indent=2, sort_keys=True))
