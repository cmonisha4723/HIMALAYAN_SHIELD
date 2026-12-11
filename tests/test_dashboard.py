"""Dashboard data-service tests; these do not require a browser session."""

import unittest

from dashboard.data_service import build_comparison, build_scenario


class DashboardScenarioTests(unittest.TestCase):
    def test_same_seed_reproduces_dashboard_scenario(self):
        first = build_scenario(seed=88, steps=4)
        second = build_scenario(seed=88, steps=4)
        self.assertEqual(first, second)

    def test_scenario_contains_integrated_monitoring_outputs(self):
        result = build_scenario(seed=9, steps=3)
        self.assertEqual(len(result["records"]), 3)
        self.assertEqual(len(result["classifications"]), 3)
        self.assertEqual(result["health_reports"][-1]["hardware_health"], "NOT_ASSESSED")
        self.assertEqual(len(result["tracking_history"][-1]["tracks"]), 1)

    def test_comparison_uses_repeatable_adjacent_seeds(self):
        first, second = build_comparison(seed=20, steps=2)
        self.assertEqual((first["seed"], second["seed"]), (20, 21))
        self.assertEqual(first, build_scenario(seed=20, steps=2))

    def test_scenario_input_validation(self):
        with self.assertRaises(ValueError):
            build_scenario(seed="bad", steps=3)
        with self.assertRaises(ValueError):
            build_scenario(seed=1, steps=0)


if __name__ == "__main__":
    unittest.main()
