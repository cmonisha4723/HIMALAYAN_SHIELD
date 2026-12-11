"""Descriptive statistics over repeatable synthetic scenario runs."""

from collections import Counter
import argparse
import csv
import json
import os

from dashboard.data_service import build_scenario


def analyze_scenarios(seeds=range(10, 20), steps=50):
    """Summarize simulated availability, categories, missing inputs, and track continuity."""
    seeds = tuple(seeds)
    if not seeds or any(not isinstance(seed, int) or isinstance(seed, bool) for seed in seeds):
        raise ValueError("seeds must contain one or more integers")
    if not isinstance(steps, int) or isinstance(steps, bool) or steps < 1:
        raise ValueError("steps must be a positive integer")

    sensor_counts = Counter()
    categories = Counter()
    observation_count = 0
    missing_count = 0
    step_count = 0
    track_pairs = continuous_pairs = 0
    track_count = 0

    for seed in seeds:
        run = build_scenario(seed, steps)
        previous_track_ids = None
        for record, assessment, tracking in zip(
            run["records"], run["classifications"], run["tracking_history"]
        ):
            step_count += 1
            categories[assessment["category"]] += 1
            current_track_ids = set()
            for slot, observation in record["observations"].items():
                if observation is None:
                    missing_count += 1
                else:
                    observation_count += 1
                    sensor_counts[slot] += 1
                    if slot == "radar" and observation.get("object_id"):
                        current_track_ids.add(observation["object_id"])
            track_count = max(track_count, len(tracking["tracks"]))
            if previous_track_ids is not None:
                track_pairs += 1
                if current_track_ids and current_track_ids.intersection(previous_track_ids):
                    continuous_pairs += 1
            previous_track_ids = current_track_ids

    total_sensor_slots = step_count * 4
    total_scenarios = len(seeds)
    return {
        "analysis": "Descriptive statistics from synthetic scenario runs",
        "seeds": list(seeds),
        "steps_per_scenario": steps,
        "scenario_count": total_scenarios,
        "total_steps": step_count,
        "total_sensor_slots": total_sensor_slots,
        "observation_count": observation_count,
        "missing_observation_count": missing_count,
        "missing_observation_frequency": missing_count / total_sensor_slots,
        "sensor_availability": {
            slot: {
                "available_observations": sensor_counts[slot],
                "total_slots": step_count,
                "availability_rate": sensor_counts[slot] / step_count,
            }
            for slot in ("radar", "rf", "eo_ir", "acoustic")
        },
        "classification_distribution": {
            category: {"count": count, "frequency": count / step_count}
            for category, count in sorted(categories.items())
        },
        "track_continuity": {
            "track_count_max_in_one_scenario": track_count,
            "consecutive_step_pairs": track_pairs,
            "continuous_pairs": continuous_pairs,
            "continuity_rate": continuous_pairs / track_pairs if track_pairs else None,
        },
        "interpretation_limit": "These are outputs of the configured simulator, not real-world detection accuracy, threat probability, or probability of interception.",
    }


def write_statistics(summary, json_path, csv_path, plot_path):
    """Save descriptive statistics and an overview plot."""
    import matplotlib.pyplot as plt

    for path in (json_path, csv_path, plot_path):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(json_path, "w", encoding="utf-8") as output:
        json.dump(summary, output, indent=2)

    rows = []
    for sensor, metrics in summary["sensor_availability"].items():
        rows.append({"metric": "sensor_availability", "category": sensor,
                     "count": metrics["available_observations"], "frequency": metrics["availability_rate"]})
    for category, metrics in summary["classification_distribution"].items():
        rows.append({"metric": "classification_distribution", "category": category,
                     "count": metrics["count"], "frequency": metrics["frequency"]})
    rows.extend([
        {"metric": "observation_count", "category": "all sensors", "count": summary["observation_count"], "frequency": ""},
        {"metric": "missing_observation_count", "category": "all sensors", "count": summary["missing_observation_count"], "frequency": summary["missing_observation_frequency"]},
        {"metric": "track_continuity", "category": "consecutive radar steps", "count": summary["track_continuity"]["continuous_pairs"], "frequency": summary["track_continuity"]["continuity_rate"]},
    ])
    with open(csv_path, "w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=("metric", "category", "count", "frequency"))
        writer.writeheader()
        writer.writerows(rows)

    plt.style.use("dark_background")
    figure, (availability_axis, category_axis) = plt.subplots(1, 2, figsize=(14, 6))
    availability = summary["sensor_availability"]
    availability_axis.bar(list(availability), [item["availability_rate"] for item in availability.values()], color="#4ecdc4")
    availability_axis.set_ylim(0, 1.05)
    availability_axis.set_ylabel("Fraction of simulated steps")
    availability_axis.set_title("Synthetic input availability")
    availability_axis.tick_params(axis="x", rotation=20)
    categories = summary["classification_distribution"]
    category_labels = {
        "CONFLICTING_SENSOR_EVIDENCE": "Conflicting sensor\nevidence",
        "SIMULATED_ACTIVITY_INDICATION": "Simulated activity\nindication",
        "NO_SIMULATED_ACTIVITY_INDICATION": "No simulated activity\nindication",
        "INSUFFICIENT_DATA": "Insufficient data",
        "INVALID_INPUT_DATA": "Invalid input data",
    }
    category_axis.bar([category_labels.get(item, item.replace("_", " ")) for item in categories],
                      [v["count"] for v in categories.values()], color="#5d8fd1")
    category_axis.set_ylabel("Scenario steps")
    category_axis.set_title("Preliminary category counts")
    category_axis.tick_params(axis="x", labelsize=8)
    figure.suptitle("HIMALAYAN SHIELD — SYNTHETIC SIMULATION STATISTICS", color="#a9eee0", fontsize=15, y=.98)
    figure.text(.5, .025, "Simulator outputs only; not real-world accuracy or interception probability.", ha="center", color="#b4c2d2", fontsize=9)
    figure.tight_layout(rect=(0, .09, 1, .93))
    figure.savefig(plot_path, dpi=160, facecolor=figure.get_facecolor())
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, nargs="+", default=tuple(range(10, 20)))
    parser.add_argument("--steps", type=int, default=50)
    parser.add_argument("--json", default="reports/simulation_statistics.json")
    parser.add_argument("--csv", default="reports/simulation_statistics.csv")
    parser.add_argument("--plot", default="diagrams/simulation_statistics.png")
    args = parser.parse_args()
    summary = analyze_scenarios(args.seeds, args.steps)
    write_statistics(summary, args.json, args.csv, args.plot)
    print(json.dumps(summary, indent=2))
    print("Saved:", args.json)
    print("Saved:", args.csv)
    print("Saved:", args.plot)


if __name__ == "__main__":
    main()
