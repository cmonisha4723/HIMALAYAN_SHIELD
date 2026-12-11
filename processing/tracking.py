"""History-only simulated observation tracking; no trajectory is inferred."""

from copy import deepcopy

from sensors.observation import ObservationValidationError, validate_observation


class SimulatedTrackManager:
    """Associate radar observations only when the simulator supplies object_id."""

    def __init__(self):
        self._tracks_by_object = {}
        self._next_track_number = 1
        self._step = 0
        self._seen_observations = {}

    def _snapshot(self, unassociated=None, duplicate=False):
        return {
            "step": self._step,
            "tracks": deepcopy(list(self._tracks_by_object.values())),
            "unassociated_observations": unassociated or [],
            "duplicate_observation_ignored": duplicate,
            "tracking_basis": "Radar history associated by simulator-provided object_id only; no position or trajectory estimated.",
        }

    def update(self, fused_record):
        """Add one fused scenario step and return a detached track snapshot."""
        if not isinstance(fused_record, dict) or not isinstance(fused_record.get("observations"), dict):
            raise ObservationValidationError("Tracker requires a fused record with observations.")
        observations = fused_record["observations"]
        expected_sensors = {
            "radar": "RADAR_SIM", "rf": "RF_SIM",
            "eo_ir": "EO_IR_SIM", "acoustic": "ACOUSTIC_SIM",
        }
        for slot, expected_sensor in expected_sensors.items():
            item = observations.get(slot)
            if item is not None:
                validate_observation(item, expected_sensor)
        radar = observations.get("radar")

        if radar is not None:
            observation_key = (radar["observation_id"], radar["timestamp"])
            previous = self._seen_observations.get(observation_key)
            if previous is not None:
                if previous != radar:
                    raise ObservationValidationError(
                        "Repeated radar observation ID and timestamp contain different data."
                    )
                return self._snapshot(duplicate=True)
            self._seen_observations[observation_key] = deepcopy(radar)

        self._step += 1
        for track in self._tracks_by_object.values():
            track["missed_steps"] += 1

        has_object_id = (
            radar is not None
            and isinstance(radar.get("object_id"), str)
            and bool(radar["object_id"].strip())
        )
        if has_object_id:
            object_key = radar["object_id"]
            track = self._tracks_by_object.get(object_key)
            if track is None:
                track = {
                    "track_id": "TRACK-{:04d}".format(self._next_track_number),
                    "simulated_object_id": object_key,
                    "first_seen": radar["timestamp"],
                    "last_seen": radar["timestamp"],
                    "missed_steps": 0,
                    "observation_history": [],
                }
                self._next_track_number += 1
                self._tracks_by_object[object_key] = track
            track["last_seen"] = radar["timestamp"]
            track["missed_steps"] = 0
            track["observation_history"].append({
                "timestamp": radar["timestamp"],
                "observation_id": radar["observation_id"],
                "sensor": "RADAR_SIM",
            })

        unassociated = []
        for key, item in observations.items():
            if item is None or (key == "radar" and has_object_id):
                continue
            if isinstance(item, dict):
                unassociated.append({
                    "sensor_slot": key,
                    "observation_id": item.get("observation_id"),
                    "timestamp": item.get("timestamp"),
                    "reason": (
                        "No simulator object_id; not associated to a track."
                        if key == "radar"
                        else "No shared simulator object identifier; not associated to a track."
                    ),
                })

        return self._snapshot(unassociated=unassociated)
