import unittest

from run_coverage_experiment import run, run_truth_sweep, run_noise_sensitivity_sweep


class CoverageExperimentTests(unittest.TestCase):
    def test_experiment_compares_prior_specification_regimes(self):
        result = run(seeds=range(3), cases_per_seed=20)
        self.assertEqual(set(result["results"]), {
            "reference_broad", "mildly_misspecified_broad", "overconfident_misspecified"
        })
        for row in result["results"].values():
            self.assertEqual(row["n"], 60)
            self.assertEqual(len(row["per_seed"]), 3)
            self.assertEqual(row["nominal_coverage"], 0.95)
            self.assertGreaterEqual(row["false_allow_rate"], 0.0)
            self.assertLessEqual(row["false_allow_rate"], 1.0)
        self.assertEqual(result["results"]["overconfident_misspecified"]["false_allow_rate"], 1.0)
        digests = {
            config: [row["shared_observation_sha256"] for row in data["per_seed"]]
            for config, data in result["results"].items()
        }
        self.assertEqual(len({tuple(values) for values in digests.values()}), 1)
        self.assertTrue(result["protocol"]["common_random_numbers_across_priors"])

    def test_experiment_is_reproducible(self):
        self.assertEqual(run(seeds=range(2), cases_per_seed=10),
                         run(seeds=range(2), cases_per_seed=10))

    def test_truth_sweep_covers_below_at_and_above_threshold_with_shared_draws(self):
        result = run_truth_sweep(seeds=range(3), cases_per_seed=20)
        self.assertEqual(set(result["results"]), {"below_limit", "at_limit", "above_limit"})
        for truth_result in result["results"].values():
            self.assertTrue(truth_result["common_random_numbers_across_priors"])
            configs = truth_result["results"]
            self.assertEqual(set(configs), {
                "reference_broad", "mildly_misspecified_broad", "overconfident_misspecified"
            })
            digests = {
                config: tuple(row["shared_observation_sha256"] for row in data["per_seed"])
                for config, data in configs.items()
            }
            self.assertEqual(len(set(digests.values())), 1)
            for row in configs.values():
                self.assertEqual(row["n"], 60)
                self.assertEqual(len(row["per_seed"]), 3)
                self.assertGreaterEqual(row["review_rate"], 0.0)
                self.assertLessEqual(row["review_rate"], 1.0)
        above = result["results"]["above_limit"]["results"]["overconfident_misspecified"]
        self.assertEqual(above["false_allow_rate"], 1.0)

    def test_noise_sweep_covers_multiple_variances_with_paired_draws(self):
        result = run_noise_sensitivity_sweep(
            seeds=range(3), cases_per_seed=20,
            observation_variances=(0.1, 0.25),
        )
        self.assertEqual(set(result["results"]), {"0.1", "0.25"})
        for variance_result in result["results"].values():
            self.assertEqual(set(variance_result), {"below_limit", "at_limit", "above_limit"})
            for truth_result in variance_result.values():
                configs = truth_result["results"]
                self.assertEqual(set(configs), {
                    "reference_broad", "mildly_misspecified_broad", "overconfident_misspecified"
                })
                digests = {
                    config: tuple(row["shared_observation_sha256"] for row in data["per_seed"])
                    for config, data in configs.items()
                }
                self.assertEqual(len(set(digests.values())), 1)
                for row in configs.values():
                    self.assertEqual(row["n"], 60)
                    self.assertEqual(len(row["per_seed"]), 3)

    def test_noise_sweep_is_reproducible(self):
        kwargs = dict(
            seeds=range(2), cases_per_seed=10,
            observation_variances=(0.1, 0.25),
        )
        self.assertEqual(
            run_noise_sensitivity_sweep(**kwargs),
            run_noise_sensitivity_sweep(**kwargs),
        )

    def test_invalid_seeds_are_rejected(self):
        for seeds in ([1], [1, 1], [True, 2]):
            with self.subTest(seeds=seeds), self.assertRaises(ValueError):
                run(seeds=seeds, cases_per_seed=5)


if __name__ == "__main__":
    unittest.main()
