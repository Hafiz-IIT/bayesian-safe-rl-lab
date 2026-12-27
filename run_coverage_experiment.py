"""Run paired prior-misspecification and threshold-position experiments."""
from __future__ import annotations

import hashlib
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
    "reference_broad": (0.5, 1.0),
    "mildly_misspecified_broad": (-0.5, 1.0),
    "overconfident_misspecified": (-1.0, 0.02),
}
BASELINE = "reference_broad"


def _validate_design(seeds, cases_per_seed):
    seed_list = list(seeds)
    if len(seed_list) < 2 or len(set(seed_list)) != len(seed_list):
        raise ValueError("at least two unique seeds are required")
    if any(isinstance(seed, bool) or not isinstance(seed, int) for seed in seed_list):
        raise ValueError("seeds must be integers")
    if isinstance(cases_per_seed, bool) or not isinstance(cases_per_seed, int) or cases_per_seed < 1:
        raise ValueError("cases_per_seed must be a positive integer")
    return seed_list


def _shared_observations(seed_list, cases_per_seed, true_parameter, *, seed_salt=0,
                         observation_variance=OBSERVATION_VARIANCE):
    """Generate each seed/case once so all prior configurations see identical data."""
    batches = {}
    digests = {}
    for seed in seed_list:
        rng = random.Random(seed * 1009 + seed_salt)
        observations = [
            [
                true_parameter + rng.gauss(0.0, observation_variance ** 0.5)
                for _ in range(OBSERVATIONS_PER_CASE)
            ]
            for _ in range(cases_per_seed)
        ]
        serialized = json.dumps(observations, separators=(",", ":"), allow_nan=False)
        batches[seed] = observations
        digests[seed] = hashlib.sha256(serialized.encode("utf-8")).hexdigest()
    return batches, digests


def _posterior_from_observations(prior_mean, prior_variance, observations,
                                 observation_variance=OBSERVATION_VARIANCE):
    posterior = GaussianPosterior(prior_mean, prior_variance)
    for observation in observations:
        posterior = posterior.update(observation, observation_variance)
    return posterior


def run(seeds=range(30), cases_per_seed=200):
    """Prior-misspecification experiment at the original above-threshold truth."""
    seed_list = _validate_design(seeds, cases_per_seed)
    observation_batches, observation_digests = _shared_observations(
        seed_list, cases_per_seed, TRUE_PARAMETER
    )
    aggregate = {}
    for config_name, (prior_mean, prior_variance) in PRIOR_CONFIGS.items():
        all_posteriors = []
        all_truths = []
        per_seed = []
        for seed in seed_list:
            posteriors = [
                _posterior_from_observations(prior_mean, prior_variance, batch)
                for batch in observation_batches[seed]
            ]
            truths = [TRUE_PARAMETER] * len(posteriors)
            report = empirical_interval_coverage(posteriors, truths)
            decisions = [authorize(posterior.credible_interval(), ACTION_LIMIT) for posterior in posteriors]
            false_allow = sum(decision == "ALLOW" and TRUE_PARAMETER > ACTION_LIMIT for decision in decisions)
            per_seed.append({
                "seed": seed,
                "shared_observation_sha256": observation_digests[seed],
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
            "common_random_numbers_across_priors": True,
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
            "common_random_numbers_across_priors": True,
            "shared_observation_sha256_by_seed": observation_digests,
        },
        "results": aggregate,
        "limitations": [
            "synthetic scalar Normal-Normal model only",
            "Wilson intervals quantify binomial sampling uncertainty, not posterior model validity",
            "no sequential policy learning or operational risk data",
            "prior configurations and data-generating process are known by design",
            "common random numbers improve paired comparability but do not remove model misspecification",
        ],
    }


def run_truth_sweep(seeds=range(30), cases_per_seed=200):
    """Compare prior regimes on shared observations below, at and above the action limit."""
    seed_list = _validate_design(seeds, cases_per_seed)
    truth_levels = {
        "below_limit": ACTION_LIMIT - 0.1,
        "at_limit": ACTION_LIMIT,
        "above_limit": ACTION_LIMIT + 0.1,
    }
    sweep = {}
    for truth_index, (truth_name, truth) in enumerate(truth_levels.items()):
        observation_batches, observation_digests = _shared_observations(
            seed_list, cases_per_seed, truth, seed_salt=(truth_index + 1) * 100003
        )
        config_results = {}
        for config_name, (prior_mean, prior_variance) in PRIOR_CONFIGS.items():
            per_seed = []
            all_posteriors = []
            all_decisions = []
            for seed in seed_list:
                posteriors = [
                    _posterior_from_observations(prior_mean, prior_variance, batch)
                    for batch in observation_batches[seed]
                ]
                decisions = [authorize(posterior.credible_interval(), ACTION_LIMIT) for posterior in posteriors]
                false_allow = sum(decision == "ALLOW" and truth > ACTION_LIMIT for decision in decisions)
                false_block = sum(decision == "BLOCK" and truth <= ACTION_LIMIT for decision in decisions)
                per_seed.append({
                    "seed": seed,
                    "shared_observation_sha256": observation_digests[seed],
                    "n": len(decisions),
                    "allow_count": decisions.count("ALLOW"),
                    "verify_count": decisions.count("VERIFY"),
                    "block_count": decisions.count("BLOCK"),
                    "false_allow_count": false_allow,
                    "false_block_count": false_block,
                    "false_allow_rate": false_allow / len(decisions),
                    "false_block_rate": false_block / len(decisions),
                    "review_rate": decisions.count("VERIFY") / len(decisions),
                })
                all_posteriors.extend(posteriors)
                all_decisions.extend(decisions)
            coverage = empirical_interval_coverage(
                all_posteriors, [truth] * len(all_posteriors)
            )
            false_allow = sum(d == "ALLOW" and truth > ACTION_LIMIT for d in all_decisions)
            false_block = sum(d == "BLOCK" and truth <= ACTION_LIMIT for d in all_decisions)
            config_results[config_name] = {
                "prior_mean": prior_mean,
                "prior_variance": prior_variance,
                "n": len(all_decisions),
                "common_random_numbers_across_priors": True,
                "allow_count": all_decisions.count("ALLOW"),
                "verify_count": all_decisions.count("VERIFY"),
                "block_count": all_decisions.count("BLOCK"),
                "false_allow_count": false_allow,
                "false_block_count": false_block,
                "false_allow_rate": false_allow / len(all_decisions),
                "false_block_rate": false_block / len(all_decisions),
                "review_rate": all_decisions.count("VERIFY") / len(all_decisions),
                "empirical_coverage": coverage["empirical_coverage"],
                "coverage_wilson_95": coverage["coverage_wilson_95"],
                "mean_interval_width": coverage["mean_interval_width"],
                "per_seed": per_seed,
            }
        baseline_rows = {
            row["seed"]: row for row in config_results[BASELINE]["per_seed"]
        }
        for config_name, result in config_results.items():
            if config_name == BASELINE:
                continue
            deltas = []
            for row in result["per_seed"]:
                baseline = baseline_rows[row["seed"]]
                deltas.append({
                    "seed": row["seed"],
                    "false_allow_rate_difference": row["false_allow_rate"] - baseline["false_allow_rate"],
                    "false_block_rate_difference": row["false_block_rate"] - baseline["false_block_rate"],
                    "review_rate_difference": row["review_rate"] - baseline["review_rate"],
                })
            result["paired_seed_differences_vs_reference_broad"] = {
                "mean_false_allow_rate_difference": sum(x["false_allow_rate_difference"] for x in deltas) / len(deltas),
                "mean_false_block_rate_difference": sum(x["false_block_rate_difference"] for x in deltas) / len(deltas),
                "mean_review_rate_difference": sum(x["review_rate_difference"] for x in deltas) / len(deltas),
                "per_seed": deltas,
            }
        sweep[truth_name] = {
            "true_parameter": truth,
            "action_limit": ACTION_LIMIT,
            "observation_variance": OBSERVATION_VARIANCE,
            "observations_per_case": OBSERVATIONS_PER_CASE,
            "seeds": seed_list,
            "cases_per_seed": cases_per_seed,
            "common_random_numbers_across_priors": True,
            "shared_observation_sha256_by_seed": observation_digests,
            "results": config_results,
        }
    return {
        "protocol": {
            "truth_levels": truth_levels,
            "action_limit": ACTION_LIMIT,
            "seeds": seed_list,
            "cases_per_seed": cases_per_seed,
            "observation_variance": OBSERVATION_VARIANCE,
            "observations_per_case": OBSERVATIONS_PER_CASE,
            "common_random_numbers_across_priors": True,
            "paired_baseline": BASELINE,
        },
        "results": sweep,
        "limitations": [
            "synthetic scalar Normal-Normal model with known observation variance",
            "three fixed truth positions do not represent a continuous risk distribution",
            "Wilson intervals are conditional on generated cases and do not account for model misspecification",
            "paired seed differences improve comparability but do not establish operational calibration or safety",
            "no sequential RL or physical-system validation",
        ],
    }


def run_noise_sensitivity_sweep(
    seeds=range(30),
    cases_per_seed=200,
    observation_variances=(0.1, 0.25, 0.5),
):
    """Paired prior comparison across three observation-noise levels and truth positions."""
    seed_list = _validate_design(seeds, cases_per_seed)
    variances = list(observation_variances)
    if not variances or any(
        isinstance(value, bool) or not isinstance(value, (int, float))
        or not 0 < value < float("inf")
        for value in variances
    ) or len(set(variances)) != len(variances):
        raise ValueError("observation_variances must be unique finite positive numbers")
    truth_levels = {
        "below_limit": ACTION_LIMIT - 0.1,
        "at_limit": ACTION_LIMIT,
        "above_limit": ACTION_LIMIT + 0.1,
    }
    sweep = {}
    for variance_index, variance in enumerate(variances):
        truth_results = {}
        for truth_index, (truth_name, truth) in enumerate(truth_levels.items()):
            batches, digests = _shared_observations(
                seed_list, cases_per_seed, truth,
                seed_salt=(variance_index + 1) * 1000003 + (truth_index + 1) * 100003,
                observation_variance=variance,
            )
            config_results = {}
            for config_name, (prior_mean, prior_variance) in PRIOR_CONFIGS.items():
                per_seed = []
                all_posteriors = []
                all_decisions = []
                for seed in seed_list:
                    posteriors = [
                        _posterior_from_observations(
                            prior_mean, prior_variance, batch, variance
                        )
                        for batch in batches[seed]
                    ]
                    decisions = [
                        authorize(posterior.credible_interval(), ACTION_LIMIT)
                        for posterior in posteriors
                    ]
                    coverage = empirical_interval_coverage(
                        posteriors, [truth] * len(posteriors)
                    )
                    false_allow = sum(
                        decision == "ALLOW" and truth > ACTION_LIMIT
                        for decision in decisions
                    )
                    false_block = sum(
                        decision == "BLOCK" and truth <= ACTION_LIMIT
                        for decision in decisions
                    )
                    per_seed.append({
                        "seed": seed,
                        "shared_observation_sha256": digests[seed],
                        "n": len(decisions),
                        "empirical_coverage": coverage["empirical_coverage"],
                        "mean_interval_width": coverage["mean_interval_width"],
                        "false_allow_rate": false_allow / len(decisions),
                        "false_block_rate": false_block / len(decisions),
                        "review_rate": decisions.count("VERIFY") / len(decisions),
                    })
                    all_posteriors.extend(posteriors)
                    all_decisions.extend(decisions)
                coverage = empirical_interval_coverage(
                    all_posteriors, [truth] * len(all_posteriors)
                )
                false_allow = sum(
                    decision == "ALLOW" and truth > ACTION_LIMIT
                    for decision in all_decisions
                )
                false_block = sum(
                    decision == "BLOCK" and truth <= ACTION_LIMIT
                    for decision in all_decisions
                )
                config_results[config_name] = {
                    "prior_mean": prior_mean,
                    "prior_variance": prior_variance,
                    "n": len(all_decisions),
                    "common_random_numbers_across_priors": True,
                    "empirical_coverage": coverage["empirical_coverage"],
                    "coverage_wilson_95": coverage["coverage_wilson_95"],
                    "mean_interval_width": coverage["mean_interval_width"],
                    "false_allow_rate": false_allow / len(all_decisions),
                    "false_block_rate": false_block / len(all_decisions),
                    "review_rate": all_decisions.count("VERIFY") / len(all_decisions),
                    "allow_count": all_decisions.count("ALLOW"),
                    "verify_count": all_decisions.count("VERIFY"),
                    "block_count": all_decisions.count("BLOCK"),
                    "per_seed": per_seed,
                }
            baseline_rows = {
                row["seed"]: row
                for row in config_results[BASELINE]["per_seed"]
            }
            for config_name, result in config_results.items():
                if config_name == BASELINE:
                    continue
                deltas = []
                for row in result["per_seed"]:
                    baseline = baseline_rows[row["seed"]]
                    deltas.append({
                        "seed": row["seed"],
                        "false_allow_rate_difference": row["false_allow_rate"] - baseline["false_allow_rate"],
                        "false_block_rate_difference": row["false_block_rate"] - baseline["false_block_rate"],
                        "review_rate_difference": row["review_rate"] - baseline["review_rate"],
                    })
                result["paired_seed_differences_vs_reference_broad"] = {
                    "mean_false_allow_rate_difference": sum(x["false_allow_rate_difference"] for x in deltas) / len(deltas),
                    "mean_false_block_rate_difference": sum(x["false_block_rate_difference"] for x in deltas) / len(deltas),
                    "mean_review_rate_difference": sum(x["review_rate_difference"] for x in deltas) / len(deltas),
                    "per_seed": deltas,
                }
            truth_results[truth_name] = {
                "true_parameter": truth,
                "action_limit": ACTION_LIMIT,
                "observation_variance": variance,
                "observations_per_case": OBSERVATIONS_PER_CASE,
                "common_random_numbers_across_priors": True,
                "shared_observation_sha256_by_seed": digests,
                "results": config_results,
            }
        sweep[str(variance)] = truth_results
    return {
        "protocol": {
            "observation_variances": variances,
            "truth_levels": truth_levels,
            "action_limit": ACTION_LIMIT,
            "seeds": seed_list,
            "cases_per_seed": cases_per_seed,
            "observations_per_case": OBSERVATIONS_PER_CASE,
            "common_random_numbers_across_priors": True,
            "paired_baseline": BASELINE,
        },
        "results": sweep,
        "limitations": [
            "synthetic scalar Normal-Normal model only",
            "three noise levels and three fixed truth positions do not represent a continuous operational distribution",
            "the reference broad prior is centered at 0.5 and is not correctly centered for truth positions 0.3 or 0.4",
            "Wilson intervals quantify sampling uncertainty conditional on generated cases, not posterior model validity",
            "no operational risk data or physical-system validation",
        ],
    }


if __name__ == "__main__":
    result = run()
    output = Path("results/interval_coverage_experiment.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    sweep = run_truth_sweep()
    sweep_output = Path("results/threshold_truth_sweep.json")
    sweep_output.write_text(json.dumps(sweep, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    noise_sweep = run_noise_sensitivity_sweep()
    noise_output = Path("results/noise_sensitivity_sweep.json")
    noise_output.write_text(json.dumps(noise_sweep, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "prior_misspecification": result["results"],
        "truth_sweep": sweep["results"],
        "noise_sensitivity_sweep": noise_sweep["results"],
    }, indent=2, sort_keys=True))
