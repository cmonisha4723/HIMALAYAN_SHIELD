
"""
HIMALAYAN SHIELD
Synthetic RF Observation Simulator
Educational simulation only.
"""

import random

from sensors.observation import make_observation, utc_timestamp


def generate_rf_observation(rng=None, scenario=None):
    if scenario is not None:
        rng = scenario.rng
        observation_id, timestamp = scenario.next_observation_id(), scenario.timestamp
    else:
        rng = rng or random.Random()
        observation_id, timestamp = "SIM-{:04d}".format(rng.randint(1, 9999)), utc_timestamp()
    return make_observation(observation_id, "RF_SIM", timestamp, {
        "signal_detected": rng.choice([True, False]),
        "signal_quality": round(rng.uniform(0.40, 0.99), 2),
    })


if __name__ == "__main__":
    print("HIMALAYAN SHIELD - RF Simulator")
    print(generate_rf_observation())
