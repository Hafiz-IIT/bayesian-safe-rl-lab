import unittest

from coverage_metrics import empirical_interval_coverage, wilson_interval
from uncertainty_gate import GaussianPosterior


class CoverageMetricsTests(unittest.TestCase):
    def test_empirical_coverage_and_interval_width(self):
        posterior = GaussianPosterior(0.0, 0.01)
        result = empirical_interval_coverage([posterior, posterior], [0.0, 0.1])
        self.assertEqual(result["n"], 2)
        self.assertEqual(result["covered"], 1)
        self.assertEqual(result["empirical_coverage"], 0.5)
        self.assertEqual(result["below_interval"], 0)
        self.assertEqual(result["above_interval"], 1)
        self.assertGreater(result["coverage_wilson_95"][1], result["coverage_wilson_95"][0])

    def test_wilson_interval_handles_boundary_counts(self):
        low = wilson_interval(0, 10)
        high = wilson_interval(10, 10)
        self.assertEqual(low[0], 0.0)
        self.assertEqual(high[1], 1.0)
        self.assertLess(low[1], high[0])

    def test_invalid_inputs_fail_closed(self):
        with self.assertRaises(ValueError):
            empirical_interval_coverage([], [])
        with self.assertRaises(ValueError):
            empirical_interval_coverage([GaussianPosterior()], [])
        with self.assertRaises(ValueError):
            empirical_interval_coverage([GaussianPosterior()], [float("nan")])
        with self.assertRaises(ValueError):
            wilson_interval(11, 10)


if __name__ == "__main__":
    unittest.main()
