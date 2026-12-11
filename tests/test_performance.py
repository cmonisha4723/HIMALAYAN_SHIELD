"""Robustness and measurement-contract tests for Phase 4."""

import random
import unittest

from dashboard.data_service import build_scenario
from processing.benchmark import run_benchmark
from processing.sensor_fusion import fuse_observations
from processing.sensor_health import assess_sensor_health
from processing.statistics import analyze_scenarios
from processing.tracking import SimulatedTrackManager
from sensors.acoustic import generate_acoustic_observation
from sensors.eo_ir import generate_eo_ir_observation
from sensors.observation import ObservationValidationError, validate_observation
from sensors.radar import generate_radar_observation
from sensors.rf_sensor import generate_rf_observation
from sensors.scenario import SimulationScenario


def _fuse(observations):
    return fuse_observations(
        observations.get("radar"), observations.get("rf"),
        observations.get("eo_ir"), observations.get("acoustic")
    )


class FunctionalAndRobustnessTests(unittest.TestCase):
    def test_each_sensor_simulator_emits_valid_synthetic_observation(self):
        generators = (
            (generate_radar_observation, "RADAR_SIM"),
            (generate_rf_observation, "RF_SIM"),
            (generate_eo_ir_observation, "EO_IR_SIM"),
            (generate_acoustic_observation, "ACOUSTIC_SIM"),
        )
        for generator, sensor in generators:
            observation = generator(rng=random.Random(32))
            validate_observation(observation, sensor)
            self.assertEqual(observation["observation_status"], "SIMULATED")

    def test_invalid_observation_structures_fail_at_fusion_and_health_boundaries(self):
        with self.assertRaises(ObservationValidationError):
            fuse_observations([], None, None, None)
        malformed = {"observation_type": "SYNTHETIC", "observations": {"radar": []}}
        health = assess_sensor_health(malformed)
        self.assertEqual(health["sensors"]["radar"]["validation"], "INVALID")

    def test_missing_radar_object_id_is_unassociated_not_fatal(self):
        observations = SimulationScenario(seed=101).generate_observations()
        del observations["radar"]["object_id"]
        result = SimulatedTrackManager().update(_fuse(observations))
        self.assertEqual(result["tracks"], [])
        self.assertEqual(result["unassociated_observations"][0]["sensor_slot"], "radar")
        self.assertIn("No simulator object_id", result["unassociated_observations"][0]["reason"])

    def test_identical_repeated_radar_observation_is_idempotent(self):
        record = _fuse(SimulationScenario(seed=102).generate_observations())
        tracker = SimulatedTrackManager()
        first = tracker.update(record)
        repeated = tracker.update(record)
        self.assertEqual(first["step"], repeated["step"])
        self.assertEqual(len(repeated["tracks"][0]["observation_history"]), 1)
        self.assertTrue(repeated["duplicate_observation_ignored"])

    def test_reused_observation_id_with_conflicting_content_is_rejected(self):
        record = _fuse(SimulationScenario(seed=103).generate_observations())
        tracker = SimulatedTrackManager()
        tracker.update(record)
        changed = {
            **record,
            "observations": {key: dict(value) if value is not None else None
                             for key, value in record["observations"].items()},
        }
        changed["observations"]["radar"]["estimated_speed_mps"] += 1
        with self.assertRaises(ObservationValidationError):
            tracker.update(changed)

    def test_different_seeds_produce_different_synthetic_scenarios(self):
        self.assertNotEqual(
            SimulationScenario(seed=1).generate_observations(),
            SimulationScenario(seed=2).generate_observations(),
        )

    def test_invalid_scenario_and_benchmark_parameters_are_rejected(self):
        for kwargs in ({"seed": True}, {"seed": 1, "steps": 0}, {"seed": 1, "steps": 501}):
            with self.assertRaises(ValueError):
                build_scenario(**kwargs)
        for kwargs in ({"sizes": ()}, {"sizes": (0,)}, {"repeats": 0}, {"seed": False}):
            with self.assertRaises(ValueError):
                run_benchmark(**kwargs)


class PerformanceAnalysisTests(unittest.TestCase):
    def test_benchmark_records_measured_timing_memory_and_repeatability(self):
        result = run_benchmark(sizes=(1, 2), repeats=2, seed=301)
        self.assertEqual(len(result["results"]), 2)
        for measurement in result["results"]:
            self.assertGreater(measurement["average_seconds"], 0)
            self.assertLessEqual(measurement["minimum_seconds"], measurement["average_seconds"])
            self.assertGreaterEqual(measurement["maximum_seconds"], measurement["average_seconds"])
            self.assertGreater(measurement["peak_traced_memory_bytes"], 0)
            self.assertTrue(measurement["repeatable"])
        self.assertTrue(result["cprofile_top_cumulative_functions"])

    def test_synthetic_statistics_have_explicit_interpretation_limit(self):
        result = analyze_scenarios(seeds=(3, 4), steps=3)
        self.assertEqual(result["total_steps"], 6)
        self.assertEqual(result["total_sensor_slots"], 24)
        self.assertEqual(result["observation_count"] + result["missing_observation_count"], 24)
        self.assertIn("not real-world", result["interpretation_limit"])


if __name__ == "__main__":
    unittest.main()
