
"""
HIMALAYAN SHIELD
Synthetic EO/IR Observation Simulator
Educational simulation only.
"""

import random

from sensors.observation import make_observation, utc_timestamp


def generate_eo_ir_observation(rng=None, scenario=None):
    if scenario is not None:
        rng = scenario.rng
        observation_id, timestamp = scenario.next_observation_id(), scenario.timestamp
    else:
        rng = rng or random.Random()
        observation_id, timestamp = "SIM-{:04d}".format(rng.randint(1, 9999)), utc_timestamp()
    return make_observation(observation_id, "EO_IR_SIM", timestamp, {
        "visual_object_detected": rng.choice([True, False]),
        "thermal_signature_detected": rng.choice([True, False]),
        "classification_confidence": round(rng.uniform(0.50, 0.99), 2),
    })


if __name__ == "__main__":
    print("HIMALAYAN SHIELD - EO/IR Simulator")
    print(generate_eo_ir_observation())
