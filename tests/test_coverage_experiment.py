import unittest

from run_coverage_experiment import run


class CoverageExperimentTests(unittest.TestCase):
    def test_experiment_compares_prior_specification_regimes(self):
        result = run(seeds=range(3), cases_per_seed=20)
        self.assertEqual(set(result["results"]), {
            "well_specified_broad", "mildly_misspecified_broad", "overconfident_misspecified"
        })
        for row in result["results"].values():
            self.assertEqual(row["n"], 60)
            self.assertEqual(len(row["per_seed"]), 3)
            self.assertEqual(row["nominal_coverage"], 0.95)
            self.assertGreaterEqual(row["false_allow_rate"], 0.0)
            self.assertLessEqual(row["false_allow_rate"], 1.0)
        self.assertEqual(result["results"]["overconfident_misspecified"]["false_allow_rate"], 1.0)

    def test_experiment_is_reproducible(self):
        self.assertEqual(run(seeds=range(2), cases_per_seed=10),
                         run(seeds=range(2), cases_per_seed=10))

    def test_invalid_seeds_are_rejected(self):
        for seeds in ([1], [1, 1], [True, 2]):
            with self.subTest(seeds=seeds), self.assertRaises(ValueError):
                run(seeds=seeds, cases_per_seed=5)


if __name__ == "__main__":
    unittest.main()
