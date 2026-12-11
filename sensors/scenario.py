"""Reproducible, synthetic multi-sensor scenario generation."""

import random
from datetime import datetime, timedelta, timezone

from sensors.observation import utc_timestamp


class SimulationScenario:
    """Owns a seeded random generator and common time/ID sequence."""

    def __init__(self, seed=None, start_time=None):
        if seed is not None and (not isinstance(seed, int) or isinstance(seed, bool)):
            raise ValueError("seed must be an integer or None.")
        if start_time is not None and not isinstance(start_time, datetime):
            raise ValueError("start_time must be a datetime or None.")
        self.seed = seed
        self.rng = random.Random(seed)
        # A fixed default keeps seeded runs byte-for-byte reproducible; callers
        # can supply a scenario start time when a different synthetic epoch is useful.
        self.timestamp = utc_timestamp(
            start_time or datetime(2026, 1, 1, tzinfo=timezone.utc)
        )
        self._next_id = 1
        self._step = 0
        self.object_id = "SIM-OBJECT-0001"

    def next_observation_id(self):
        """Return a unique, deterministic ID within this scenario."""
        observation_id = "SIM-{:04d}".format(self._next_id)
        self._next_id += 1
        return observation_id

    def generate_observations(self):
        """Generate one four-sensor observation set sharing timestamp and IDs."""
        from sensors.acoustic import generate_acoustic_observation
        from sensors.eo_ir import generate_eo_ir_observation
        from sensors.radar import generate_radar_observation
        from sensors.rf_sensor import generate_rf_observation

        if self._step:
            previous = datetime.fromisoformat(self.timestamp)
            self.timestamp = utc_timestamp(previous + timedelta(seconds=1))
        self._step += 1
        return {
            "radar": generate_radar_observation(scenario=self),
            "rf": generate_rf_observation(scenario=self),
            "eo_ir": generate_eo_ir_observation(scenario=self),
            "acoustic": generate_acoustic_observation(scenario=self),
        }
