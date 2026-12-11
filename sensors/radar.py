
"""
HIMALAYAN SHIELD
Synthetic Radar Observation Simulator

Educational simulation only.
Does not interface with real radar hardware.
"""

import random

from sensors.observation import make_observation, utc_timestamp


def generate_radar_observation(rng=None, scenario=None):
    """Generate one synthetic airborne-object observation."""
    if scenario is not None:
        rng = scenario.rng
        observation_id, timestamp = scenario.next_observation_id(), scenario.timestamp
        object_id = scenario.object_id
    else:
        rng = rng or random.Random()
        observation_id, timestamp = "SIM-{:04d}".format(rng.randint(1, 9999)), utc_timestamp()
        object_id = "SIM-{:04d}".format(rng.randint(1000, 9999))
    return make_observation(observation_id, "RADAR_SIM", timestamp, {
        "object_id": object_id,
        "detection_confidence": round(rng.uniform(0.70, 0.99), 2),
        "estimated_altitude_m": round(rng.uniform(50, 500), 1),
        "estimated_speed_mps": round(rng.uniform(5, 35), 1),
    })


if __name__ == "__main__":
    print("HIMALAYAN SHIELD - Radar Simulator")
    print(generate_radar_observation())
