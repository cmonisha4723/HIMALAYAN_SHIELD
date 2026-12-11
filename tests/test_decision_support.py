"""Tests for classification summaries, history tracking, and sensor input health."""

import unittest

from processing.classification import classify_fused_observations
from processing.sensor_fusion import fuse_observations
from processing.sensor_health import assess_sensor_health
from processing.tracking import SimulatedTrackManager
from sensors.observation import ObservationValidationError
from sensors.scenario import SimulationScenario


def fused_from(observations):
    return fuse_observations(
        observations.get("radar"), observations.get("rf"),
        observations.get("eo_ir"), observations.get("acoustic")
    )


class ClassificationTests(unittest.TestCase):
    def test_classification_is_repeatable_and_explains_its_basis(self):
        record = fused_from(SimulationScenario(seed=24).generate_observations())
        first = classify_fused_observations(record)
        self.assertEqual(first, classify_fused_observations(record))
        self.assertIn("category", first)
        self.assertIn("supporting_sensors", first)
        self.assertIn("not a probability", first["evidence_strength_note"])
        self.assertIn("no real-world threat identification", first["basis"])

    def test_conflicting_and_missing_observations_are_explicit(self):
        observations = SimulationScenario(seed=5).generate_observations()
        observations["rf"]["signal_detected"] = False
        observations["eo_ir"]["visual_object_detected"] = False
        observations["eo_ir"]["thermal_signature_detected"] = False
        observations["acoustic"]["sound_event_detected"] = False
        result = classify_fused_observations(fused_from(observations))
        self.assertEqual(result["category"], "CONFLICTING_SENSOR_EVIDENCE")

        sparse = fused_from({"radar": None, "rf": None, "eo_ir": None, "acoustic": None})
        self.assertEqual(classify_fused_observations(sparse)["category"], "INSUFFICIENT_DATA")

    def test_invalid_fused_input_is_reported(self):
        record = fused_from(SimulationScenario(seed=7).generate_observations())
        record["observations"]["rf"]["signal_quality"] = 2.0
        result = classify_fused_observations(record)
        self.assertEqual(result["category"], "INVALID_INPUT_DATA")
        self.assertEqual(result["invalid_sensors"][0]["sensor"], "rf")


class TrackingTests(unittest.TestCase):
    def test_track_identifier_and_history_persist_across_steps(self):
        scenario = SimulationScenario(seed=41)
        tracker = SimulatedTrackManager()
        first = tracker.update(fused_from(scenario.generate_observations()))
        second = tracker.update(fused_from(scenario.generate_observations()))
        self.assertEqual(first["tracks"][0]["track_id"], second["tracks"][0]["track_id"])
        self.assertEqual(len(second["tracks"][0]["observation_history"]), 2)
        self.assertNotEqual(
            second["tracks"][0]["observation_history"][0]["timestamp"],
            second["tracks"][0]["observation_history"][1]["timestamp"],
        )
        self.assertIn("no position or trajectory", second["tracking_basis"])

    def test_missing_radar_marks_track_missed_without_inventing_linkage(self):
        scenario = SimulationScenario(seed=42)
        tracker = SimulatedTrackManager()
        first = fused_from(scenario.generate_observations())
        tracker.update(first)
        observations = scenario.generate_observations()
        observations["radar"] = None
        result = tracker.update(fused_from(observations))
        self.assertEqual(result["tracks"][0]["missed_steps"], 1)
        self.assertEqual(len(result["tracks"][0]["observation_history"]), 1)
        self.assertEqual(len(result["unassociated_observations"]), 3)

    def test_invalid_radar_is_rejected_before_tracking(self):
        record = fused_from(SimulationScenario(seed=9).generate_observations())
        record["observations"]["radar"]["estimated_speed_mps"] = -1
        with self.assertRaises(ObservationValidationError):
            SimulatedTrackManager().update(record)


class SensorHealthTests(unittest.TestCase):
    def test_full_valid_inputs_are_ready_but_hardware_is_not_assessed(self):
        record = fused_from(SimulationScenario(seed=12).generate_observations())
        result = assess_sensor_health(record)
        self.assertEqual(result["system_summary"], "READY")
        self.assertEqual(result["hardware_health"], "NOT_ASSESSED")
        self.assertEqual(result["available_inputs"], 4)

    def test_missing_and_invalid_inputs_are_reported(self):
        observations = SimulationScenario(seed=14).generate_observations()
        observations["rf"] = None
        record = fused_from(observations)
        record["observations"]["eo_ir"]["classification_confidence"] = 4
        result = assess_sensor_health(record)
        self.assertEqual(result["system_summary"], "INVALID_INPUTS")
        self.assertEqual(result["sensors"]["rf"]["availability"], "MISSING")
        self.assertEqual(result["sensors"]["eo_ir"]["validation"], "INVALID")
        self.assertEqual(result["missing_inputs"], 1)
        self.assertEqual(result["invalid_inputs"], 1)

    def test_only_missing_inputs_are_degraded(self):
        record = fused_from({"radar": None, "rf": None, "eo_ir": None, "acoustic": None})
        self.assertEqual(assess_sensor_health(record)["system_summary"], "DEGRADED")


if __name__ == "__main__":
    unittest.main()
