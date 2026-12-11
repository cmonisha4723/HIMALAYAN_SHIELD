
from processing.classification import classify_fused_observations
from processing.sensor_health import assess_sensor_health
from processing.sensor_fusion import fuse_observations
from processing.tracking import SimulatedTrackManager
from sensors.scenario import SimulationScenario


def main():

    print("=" * 55)
    print("       HIMALAYAN SHIELD - CUAS MONITORING")
    print("=" * 55)

    scenario = SimulationScenario(seed=42)
    observations = scenario.generate_observations()

    fused_data = fuse_observations(
        observations["radar"], observations["rf"],
        observations["eo_ir"], observations["acoustic"]
    )

    print("\nSENSOR AVAILABILITY")

    for sensor, status in fused_data["sensor_status"].items():
        print(f"{sensor.upper():12} : {status}")

    print(
        f"\nAvailable sensors: "
        f"{fused_data['available_sensors']}/"
        f"{fused_data['total_sensors']}"
    )

    print("\nFusion record created successfully.")
    print("Data type:", fused_data["observation_type"])

    health = assess_sensor_health(fused_data)
    print("\nSIMULATION INPUT HEALTH")
    print("Summary:", health["system_summary"])
    print("Hardware health:", health["hardware_health"])

    assessment = classify_fused_observations(fused_data)
    print("\nPRELIMINARY SIMULATED ASSESSMENT")
    print("Category:", assessment["category"])
    print("Supporting sensors:", ", ".join(assessment["supporting_sensors"]) or "none")
    print("Basis:", assessment["basis"])

    tracker = SimulatedTrackManager()
    tracking = tracker.update(fused_data)
    print("\nSIMULATED TRACK HISTORY")
    print("Tracks:", len(tracking["tracks"]))
    print("Tracking basis:", tracking["tracking_basis"])


if __name__ == "__main__":
    main()
