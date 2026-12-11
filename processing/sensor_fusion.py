
"""
HIMALAYAN SHIELD
Multi-Sensor Observation Fusion

Educational simulation using synthetic data only.
"""

from sensors.observation import ObservationValidationError, validate_observation


def fuse_observations(radar, rf, eo_ir, acoustic):

    expected_sensors = (
        (radar, "RADAR_SIM"),
        (rf, "RF_SIM"),
        (eo_ir, "EO_IR_SIM"),
        (acoustic, "ACOUSTIC_SIM"),
    )
    for observation, sensor in expected_sensors:
        if observation is not None:
            try:
                validate_observation(observation, sensor)
            except ObservationValidationError as exc:
                raise ObservationValidationError("Invalid {} input: {}".format(sensor, exc)) from exc

    observations = {
        "radar": radar,
        "rf": rf,
        "eo_ir": eo_ir,
        "acoustic": acoustic
    }

    sensor_status = {
        "radar": "AVAILABLE" if radar else "MISSING",
        "rf": "AVAILABLE" if rf else "MISSING",
        "eo_ir": "AVAILABLE" if eo_ir else "MISSING",
        "acoustic": "AVAILABLE" if acoustic else "MISSING"
    }

    available_count = sum(
        status == "AVAILABLE"
        for status in sensor_status.values()
    )

    first_observation = next((item for item in observations.values() if item is not None), None)
    record = {
        "system": "HIMALAYAN SHIELD",
        "timestamp": first_observation["timestamp"] if first_observation else None,
        "observation_type": "SYNTHETIC",
        "available_sensors": available_count,
        "total_sensors": 4,
        "sensor_status": sensor_status,
        "observations": observations
    }

    return record
