"""Shared data model and validation for synthetic sensor observations."""

from dataclasses import dataclass
from datetime import datetime, timezone
import math
from typing import Any, Dict, Mapping


class ObservationValidationError(ValueError):
    """Raised when an observation does not match the simulator data contract."""


@dataclass(frozen=True)
class SyntheticObservation:
    """Common envelope for one synthetic sensor reading."""

    observation_id: str
    sensor: str
    timestamp: str
    values: Mapping[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        """Return a legacy-compatible flattened dictionary."""
        return {
            "observation_id": self.observation_id,
            "sensor": self.sensor,
            "timestamp": self.timestamp,
            **dict(self.values),
            "observation_status": "SIMULATED",
        }


_REQUIRED_FIELDS = {
    "RADAR_SIM": {
        "detection_confidence": (int, float),
        "estimated_altitude_m": (int, float),
        "estimated_speed_mps": (int, float),
    },
    "RF_SIM": {"signal_detected": bool, "signal_quality": (int, float)},
    "EO_IR_SIM": {
        "visual_object_detected": bool,
        "thermal_signature_detected": bool,
        "classification_confidence": (int, float),
    },
    "ACOUSTIC_SIM": {
        "sound_event_detected": bool,
        "classification_confidence": (int, float),
    },
}


def validate_observation(observation: Mapping[str, Any], expected_sensor: str = None) -> None:
    """Validate an observation envelope and sensor-specific synthetic values."""
    if not isinstance(observation, Mapping):
        raise ObservationValidationError("Observation must be a mapping or None.")
    sensor = observation.get("sensor")
    if sensor not in _REQUIRED_FIELDS:
        raise ObservationValidationError("Unknown or missing sensor identifier.")
    if expected_sensor is not None and sensor != expected_sensor:
        raise ObservationValidationError(
            "Expected sensor {}, got {}.".format(expected_sensor, sensor)
        )
    if not isinstance(observation.get("observation_id"), str) or not observation["observation_id"].strip():
        raise ObservationValidationError("observation_id must be a non-empty string.")
    timestamp = observation.get("timestamp")
    if not isinstance(timestamp, str):
        raise ObservationValidationError("timestamp must be an ISO 8601 string.")
    try:
        datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ObservationValidationError("timestamp must be an ISO 8601 string.") from exc
    if observation.get("observation_status") != "SIMULATED":
        raise ObservationValidationError("observation_status must be SIMULATED.")

    for field, expected_type in _REQUIRED_FIELDS[sensor].items():
        value = observation.get(field)
        numeric_only = expected_type == (int, float)
        if field not in observation or not isinstance(value, expected_type) or (numeric_only and isinstance(value, bool)):
            raise ObservationValidationError(
                "{} requires field {!r} with type {}.".format(
                    sensor, field, getattr(expected_type, "__name__", "numeric")
                )
            )
        if isinstance(value, bool):
            continue
        if not math.isfinite(float(value)):
            raise ObservationValidationError("{} must be finite.".format(field))
        if not 0.0 <= float(value) <= 1.0 and field.endswith("confidence"):
            raise ObservationValidationError("{} must be between 0 and 1.".format(field))
        if field in ("signal_quality",) and not 0.0 <= float(value) <= 1.0:
            raise ObservationValidationError("{} must be between 0 and 1.".format(field))
        if float(value) < 0:
            raise ObservationValidationError("{} cannot be negative.".format(field))


def make_observation(observation_id: str, sensor: str, timestamp: str, values: Mapping[str, Any]) -> Dict[str, Any]:
    """Build and validate a flattened synthetic observation."""
    if sensor not in _REQUIRED_FIELDS:
        raise ObservationValidationError("Unknown sensor identifier: {}".format(sensor))
    data = SyntheticObservation(observation_id, sensor, timestamp, values).to_dict()
    validate_observation(data)
    return data


def utc_timestamp(value: datetime = None) -> str:
    """Format a timestamp consistently in UTC with microsecond precision."""
    value = value or datetime.now(timezone.utc)
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat(timespec="microseconds")
