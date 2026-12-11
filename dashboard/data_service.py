"""Dashboard-facing assembly of reproducible synthetic scenario runs."""

from processing.classification import classify_fused_observations
from processing.sensor_fusion import fuse_observations
from processing.sensor_health import assess_sensor_health
from processing.tracking import SimulatedTrackManager
from sensors.scenario import SimulationScenario


def build_scenario(seed=42, steps=12):
    """Build a reproducible multi-step scenario using project processing modules."""
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("seed must be an integer")
    if not isinstance(steps, int) or isinstance(steps, bool) or steps < 1 or steps > 500:
        raise ValueError("steps must be an integer between 1 and 500")

    scenario = SimulationScenario(seed=seed)
    tracker = SimulatedTrackManager()
    records, classifications, tracking_history, health_reports = [], [], [], []
    for _ in range(steps):
        observations = scenario.generate_observations()
        fused = fuse_observations(
            observations["radar"], observations["rf"],
            observations["eo_ir"], observations["acoustic"]
        )
        records.append(fused)
        classifications.append(classify_fused_observations(fused))
        tracking_history.append(tracker.update(fused))
        health_reports.append(assess_sensor_health(fused))

    return {
        "seed": seed,
        "steps": steps,
        "records": records,
        "classifications": classifications,
        "tracking_history": tracking_history,
        "health_reports": health_reports,
    }


def build_comparison(seed, steps=12):
    """Return two independent reproducible runs for adjacent integer seeds."""
    return [build_scenario(seed, steps), build_scenario(seed + 1, steps)]
