"""Unit tests for the synthetic observation foundation."""

import unittest
from datetime import datetime, timezone

from processing.sensor_fusion import fuse_observations
from sensors.observation import ObservationValidationError, validate_observation
from sensors.scenario import SimulationScenario


class ObservationFoundationTests(unittest.TestCase):
    def test_seeded_scenarios_are_reproducible(self):
        first = SimulationScenario(seed=814).generate_observations()
        second = SimulationScenario(seed=814).generate_observations()
        self.assertEqual(first, second)

    def test_observation_ids_are_unique_and_timestamps_are_shared(self):
        scenario = SimulationScenario(
            seed=4, start_time=datetime(2026, 1, 2, tzinfo=timezone.utc)
        )
        observations = scenario.generate_observations()
        self.assertEqual(len({item["observation_id"] for item in observations.values()}), 4)
        self.assertEqual(len({item["timestamp"] for item in observations.values()}), 1)
        self.assertEqual(len({item["observation_status"] for item in observations.values()}), 1)

    def test_all_generated_sensor_inputs_validate_and_fuse(self):
        observations = SimulationScenario(seed=99).generate_observations()
        for item in observations.values():
            validate_observation(item)
        fused = fuse_observations(
            observations["radar"], observations["rf"],
            observations["eo_ir"], observations["acoustic"]
        )
        self.assertEqual(fused["available_sensors"], 4)

    def test_missing_sensor_remains_supported(self):
        observations = SimulationScenario(seed=10).generate_observations()
        fused = fuse_observations(
            observations["radar"], None, observations["eo_ir"], observations["acoustic"]
        )
        self.assertEqual(fused["available_sensors"], 3)

    def test_validation_rejects_malformed_values(self):
        observation = SimulationScenario(seed=2).generate_observations()["rf"]
        observation["signal_quality"] = 1.5
        with self.assertRaises(ObservationValidationError):
            validate_observation(observation)

    def test_fusion_rejects_wrong_sensor_in_slot(self):
        observations = SimulationScenario(seed=3).generate_observations()
        with self.assertRaises(ObservationValidationError):
            fuse_observations(
                observations["rf"], observations["rf"],
                observations["eo_ir"], observations["acoustic"]
            )

    def test_bad_seed_has_clear_error(self):
        with self.assertRaisesRegex(ValueError, "seed must be an integer"):
            SimulationScenario(seed="abc")


if __name__ == "__main__":
    unittest.main()
