# HIMALAYAN SHIELD — Performance and Statistical Analysis

**Run date:** 10 December 2026  
**Workload:** Reproducible synthetic scenario assembly (scenario generation, fusion, classification, tracking, and input-health assessment).

## Environment and method

- CPython 3.10.0, 64-bit, Windows platform reported as `Windows-10-10.0.26300-SP0`
- Processor reported by Python: `Intel64 Family 6 Model 140 Stepping 1, GenuineIntel`
- NumPy 2.2.6, Pandas 2.3.3, Plotly 7.2.0, Streamlit 1.65.0
- Fixed seed: 4242
- One untimed warm-up per scenario size, followed by seven timed repetitions using `time.perf_counter()`.
- Peak Python allocations measured on one additional run per size with `tracemalloc`; this does not include interpreter or native-library resident memory.
- `cProfile` was run separately on the 200-step workload; its instrumented duration is not comparable to the unprofiled timings below.

## Measured benchmark results

| Steps | Repetitions | Average (s) | Minimum (s) | Maximum (s) | Peak traced memory (MiB) | Repeatable |
|---:|---:|---:|---:|---:|---:|:---:|
| 1 | 7 | 0.000223 | 0.000145 | 0.000285 | 0.007 | Yes |
| 10 | 7 | 0.002446 | 0.001504 | 0.002990 | 0.063 | Yes |
| 50 | 7 | 0.014400 | 0.012206 | 0.017327 | 0.619 | Yes |
| 100 | 7 | 0.035659 | 0.030283 | 0.039466 | 1.833 | Yes |
| 200 | 7 | 0.094495 | 0.087101 | 0.123017 | 5.978 | Yes |

The per-repetition samples and the complete environment metadata are in [`performance_benchmark.json`](performance_benchmark.json); the summary table is also available as [`performance_benchmark.csv`](performance_benchmark.csv).

## Profiling observation

For the 200-step profiled run, `SimulatedTrackManager.update()` accumulated about 0.260 seconds of cProfile cumulative time. Deep-copy operations used for detached track-history snapshots accounted for about 0.249 seconds cumulative in the same instrumented profile. This indicates that copying the growing observation history is the main cost in that workload. The benchmark measures the full current application assembly path; the figures above should be read as measured prototype behavior, not a performance target.

## Descriptive synthetic scenario statistics

Ten seeds (10 through 19), 50 steps each, produced 500 steps and 2,000 sensor slots:

- Radar, RF, EO/IR, and acoustic inputs were each available in 500/500 steps (100%).
- 2,000 observations were present; 0/2,000 slots were missing (0%).
- Preliminary category distribution: `CONFLICTING_SENSOR_EVIDENCE` 416/500 (83.2%); `SIMULATED_ACTIVITY_INDICATION` 84/500 (16.8%).
- There was one simulator-provided radar object ID per scenario. Across 490 adjacent step pairs, 490 pairs retained the same ID (100% continuity under this generator).

Files: [`simulation_statistics.json`](simulation_statistics.json), [`simulation_statistics.csv`](simulation_statistics.csv), and [`simulation_statistics.png`](../diagrams/simulation_statistics.png).

These counts describe only this synthetic generator and selected seeds. They are not real-world detection rates, confidence calibration, threat probabilities, or interception probabilities. In particular, the generator always emits all four input records, so availability and track-continuity rates here are determined by simulator design.
