"""Reproducible timing, peak-memory, and cProfile measurements for scenarios."""

import argparse
import cProfile
import importlib.metadata
import json
import os
import platform
import pstats
import sys
import time
import tracemalloc
from io import StringIO

from dashboard.data_service import build_scenario


def _profile_scenario(seed, steps):
    profiler = cProfile.Profile()
    profiler.runcall(build_scenario, seed, steps)
    stream = StringIO()
    stats = pstats.Stats(profiler, stream=stream).strip_dirs().sort_stats("cumulative")
    functions = []
    for (filename, line, name), (primitive_calls, calls, total, cumulative, _callers) in sorted(
        stats.stats.items(), key=lambda item: item[1][3], reverse=True
    )[:10]:
        functions.append({
            "function": "{}:{} ({})".format(filename, line, name),
            "calls": calls,
            "primitive_calls": primitive_calls,
            "total_seconds": total,
            "cumulative_seconds": cumulative,
        })
    return functions


def run_benchmark(sizes=(1, 10, 100), repeats=5, seed=123):
    """Measure full dashboard scenario assembly at each requested step count."""
    sizes = tuple(sizes)
    if not sizes or any(not isinstance(size, int) or isinstance(size, bool) or size < 1 for size in sizes):
        raise ValueError("sizes must contain one or more positive integers")
    if not isinstance(repeats, int) or isinstance(repeats, bool) or repeats < 1:
        raise ValueError("repeats must be a positive integer")
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("seed must be an integer")

    results = []
    for steps in sizes:
        # Prime imports, caches, and allocator paths outside the reported repeats.
        build_scenario(seed, steps)
        durations = []
        for _ in range(repeats):
            start = time.perf_counter()
            build_scenario(seed, steps)
            durations.append(time.perf_counter() - start)

        tracemalloc.start()
        build_scenario(seed, steps)
        _current_bytes, peak_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        repeated = build_scenario(seed, steps) == build_scenario(seed, steps)
        results.append({
            "scenario_steps": steps,
            "repeats": repeats,
            "seed": seed,
            "average_seconds": sum(durations) / len(durations),
            "minimum_seconds": min(durations),
            "maximum_seconds": max(durations),
            "peak_traced_memory_bytes": peak_bytes,
            "repeatable": repeated,
            "timings_seconds": durations,
        })

    profile_steps = max(sizes)
    return {
        "benchmark": "HIMALAYAN SHIELD synthetic scenario assembly",
        "measurement_scope": "Scenario generation, fusion, classification, tracking, and input health summary.",
        "memory_note": "Peak Python allocations from tracemalloc for one additional run; excludes interpreter and native-library resident memory.",
        "environment": {
            "python": sys.version,
            "implementation": platform.python_implementation(),
            "platform": platform.platform(),
            "processor": platform.processor() or "not reported by platform module",
            "dependencies": {
                name: importlib.metadata.version(name)
                for name in ("numpy", "pandas", "plotly", "streamlit")
            },
        },
        "results": results,
        "cprofile_largest_scenario_steps": profile_steps,
        "cprofile_top_cumulative_functions": _profile_scenario(seed, profile_steps),
    }


def write_benchmark_results(result, json_path, csv_path):
    """Write benchmark results in JSON and one-row-per-size CSV formats."""
    import csv

    os.makedirs(os.path.dirname(json_path) or ".", exist_ok=True)
    os.makedirs(os.path.dirname(csv_path) or ".", exist_ok=True)
    with open(json_path, "w", encoding="utf-8") as output:
        json.dump(result, output, indent=2)
    fields = (
        "scenario_steps", "repeats", "seed", "average_seconds", "minimum_seconds",
        "maximum_seconds", "peak_traced_memory_bytes", "repeatable",
    )
    with open(csv_path, "w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        writer.writerows({field: row[field] for field in fields} for row in result["results"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sizes", type=int, nargs="+", default=(1, 10, 100))
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--seed", type=int, default=123)
    parser.add_argument("--json", default="reports/performance_benchmark.json")
    parser.add_argument("--csv", default="reports/performance_benchmark.csv")
    args = parser.parse_args()
    result = run_benchmark(args.sizes, args.repeats, args.seed)
    write_benchmark_results(result, args.json, args.csv)
    print(json.dumps(result, indent=2))
    print("Saved:", args.json)
    print("Saved:", args.csv)


if __name__ == "__main__":
    main()
