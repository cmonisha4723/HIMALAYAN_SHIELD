# HIMALAYAN SHIELD
## Design and Development of a Multi-Layer Counter-Unmanned Aircraft System (CUAS) for Border Surveillance and Protection

### Final Engineering Project Report

**Project classification:** Educational, conceptual, synthetic monitoring prototype  
**Representative environment:** Eastern Ladakh, India (conceptual context only)  
**Software environment:** Python 3.10, Windows, Streamlit, Pandas, Plotly, Matplotlib  
**Report date:** 10 December 2026

> **Safety and interpretation statement.** This software generates and processes synthetic records only. It is not connected to surveillance equipment and has not been validated in field conditions. It provides no operational jamming, weapon control, autonomous engagement, interception, or tactical deployment functions. No reported simulation statistic is a real-world detection rate, threat probability, or probability of interception.

## 1. Abstract

HIMALAYAN SHIELD is a modular engineering prototype for educational exploration of multi-sensor observation handling in a conceptual counter-unmanned aircraft system (CUAS) monitoring workflow. Four software simulators generate radar-style, radio-frequency (RF), electro-optical/infrared (EO/IR), and acoustic records. A shared observation envelope provides synthetic observation identifiers, timestamps, sensor-specific fields, and a simulation status. Processing modules validate and aggregate observations, produce transparent preliminary evidence categories, maintain radar observation history by simulator-provided object identifier, and report input availability and data validation. A Streamlit dashboard displays seeded scenarios and descriptive analytics.

Verification included 29 passing unit tests, successful Python compilation, and a successful local Streamlit server startup check. Browser-level dashboard testing could not be completed because the available desktop automation helper failed to initialize. A reproducible benchmark over 1, 10, 50, 100, and 200 steps measured mean scenario assembly times from 0.000223 s to 0.094495 s and traced Python peak allocations from 0.007 MiB to 5.978 MiB on the recorded environment. A separate set of ten 50-step seeded runs produced 2,000/2,000 available sensor records, 83.2% conflicting-evidence categories, and 100% same-ID continuity between adjacent radar steps. Those values are simulator outputs determined by current rules, not measured operational performance.

## 2. Introduction

Small uncrewed aircraft systems can be observed through different sensing modalities. A conceptual monitoring system may bring those observations together for operator review. The project title uses CUAS as an engineering context, while the implemented deliverable is deliberately limited to simulation, observation aggregation, and human-facing monitoring.

The prototype was built in phases: synthetic sensor generation and validation; decision-support processing; Streamlit dashboard; verification and performance analysis; and final engineering documentation. This report describes the resulting source tree and observed test and benchmark results, distinguishing working software from design context and proposed future work.

## 3. Background and overview of CUAS

As general background, the U.S. Government Accountability Office describes counter-drone technologies in detection and mitigation categories and discusses modalities including radar, RF, infrared, and acoustic sensing [1]. That report concerns the United States and is cited here only as a general technology overview; it does not establish Indian law, Eastern Ladakh operating conditions, or any capability of this prototype.

HIMALAYAN SHIELD implements synthetic observation generation for four of those sensing styles and an interface for reviewing simulated outputs. It does not implement mitigation. The software term “fusion” refers to validating and assembling records and availability state. It does not imply a physical-state estimator or a mature operational sensor-fusion algorithm.

## 4. Problem statement

For an educational engineering demonstration, separate synthetic sensor readings need a consistent data format and a repeatable processing path. Without that foundation, missing inputs, incompatible records, conflicting indications, history continuity, and system-input status are difficult to demonstrate consistently. The project addresses this software demonstration problem with seeded synthetic records, modular processing, an interactive dashboard, automated checks, and measured workload analysis.

## 5. Objectives

The project objectives are to:

1. Generate synthetic multi-sensor observations using four modular sensor simulators.
2. Validate a common observation envelope and support reproducible seeded scenarios.
3. Aggregate available observations and identify missing inputs.
4. Summarize supporting and contrary synthetic evidence with clear interpretation limits.
5. Retain simulated radar observation history using an explicit simulator object identifier.
6. Report input presence and schema/value validation separately from hardware health.
7. Present scenario records and descriptive statistics in a navigable Streamlit dashboard.
8. Verify functional behavior and report measured execution and traced allocation results.

## 6. Scope and limitations

### 6.1 Implemented

- Four software-only synthetic sensor generators.
- Common validated observation records with a simulation flag.
- Seeded multi-step scenario generation.
- Input validation and fused-record assembly.
- Rule-based preliminary evidence categorization.
- History-only radar track association and missed-step recording.
- Synthetic input availability and validation summaries.
- Streamlit monitoring and analytics interface.
- Unit tests, repeatable benchmark, and descriptive statistical reports.

### 6.2 Conceptual context only

- Border-surveillance monitoring and Eastern Ladakh as a representative high-altitude engineering context.
- A human reviewer interpreting synthetic status, evidence, and history.
- Multi-sensor monitoring as a system-engineering arrangement.

### 6.3 Not implemented

- Real sensor or network interfaces; field data; hardware health monitoring.
- Geospatial location, common-coordinate fusion, or target-state estimation.
- Calibrated probability, validated threat identity, or operational threat assessment.
- Real-time sensor ingest or latency guarantees.
- Jamming, weapon control, autonomous engagement, interception, or deployment logic.

## 7. Conceptual high-altitude environmental context

Eastern Ladakh is used as the project’s representative environmental context because it is specified in the project brief. The software does not encode location-specific elevation, terrain, weather, atmospheric propagation, cold-temperature effects, line-of-sight, power constraints, or communications behavior. The altitude, speed, signal quality, event flags, and confidence fields are sampled from synthetic ranges, not from a Ladakh environmental model. Any future site-specific modeling would need separately sourced assumptions and review.

## 8. Existing detection technologies

The selected software observation families are radar-style motion/altitude/speed fields; RF signal presence and quality; EO/IR visual and thermal event flags; and acoustic event detection. These names describe the type of synthetic record being generated. No physical sensor design, frequency band, antenna, camera, microphone, detection range, resolution, environmental rating, or supplier specification is part of this project.

The broader literature treats detection and mitigation as distinct areas [1]. This project implements only synthetic detection-style records and monitoring. It intentionally excludes mitigation functions.

## 9. Proposed HIMALAYAN SHIELD architecture

The implemented pipeline begins with a seeded scenario engine and four synthetic sensor modules. A shared observation contract validates each sensor output. Fusion creates a synthetic record with observation slots and availability. Classification, tracking, and health modules derive their respective summaries. The dashboard displays those results for human review.

### Conceptual monitoring workflow

1. A user selects a seed and scenario length in the dashboard or uses the console entry point.
2. The scenario engine generates a step of four synthetic records with common scenario time and unique observation IDs.
3. The observation contract validates each generated record; fusion assembles the records and reports any missing slots.
4. Classification, track history, and input-health modules generate separate summaries from the fused record.
5. The dashboard displays the current step and scenario-level analytics for human review. Any real-world decision process is outside the software; the prototype does not actuate or prescribe a response.

![Figure 1. Overall implemented synthetic monitoring architecture.](../diagrams/system_architecture.png)

### Figure 1 caption

Overall HIMALAYAN SHIELD architecture. Sensor inputs are synthetic, and the user-facing endpoint is monitoring and human review; there is no operational mitigation path.

## 10. Sensor subsystem descriptions

| Subsystem | Implemented synthetic fields | Intended role in the demonstration | Important boundary |
|---|---|---|---|
| Radar (`sensors/radar.py`) | `object_id`, `detection_confidence`, `estimated_altitude_m`, `estimated_speed_mps` | Demonstrate numeric synthetic observation fields and radar-ID history association. | Estimated fields are generated values, not measurements. |
| RF (`sensors/rf_sensor.py`) | `signal_detected`, `signal_quality` | Demonstrate a boolean signal indication and a bounded quality field. | No RF receiver, protocol decoder, or waveform processing. |
| EO/IR (`sensors/eo_ir.py`) | visual and thermal boolean flags, `classification_confidence` | Demonstrate two independent synthetic visual/thermal indications. | No imagery, optics, thermal camera, or image classifier. |
| Acoustic (`sensors/acoustic.py`) | `sound_event_detected`, `classification_confidence` | Demonstrate a synthetic sound-event indication. | No audio capture, spectral analysis, or acoustic classifier. |

Each record includes `observation_id`, `sensor`, `timestamp`, sensor-specific fields, and `observation_status: SIMULATED`. Seeded scenarios use a common UTC timestamp for each step and generate successive observation IDs.

![Figure 2. Four sensor simulators feeding the shared synthetic observation envelope.](../diagrams/sensor_observation_architecture.png)

### Figure 2 caption

Four independent sensor record types use a shared envelope. Their fields represent simulation inputs and are not claims about physical sensor specifications.

## 11. Multi-sensor data fusion

`processing.sensor_fusion.fuse_observations()` validates each non-missing input against the expected sensor identity for its slot. A missing record can be passed as `None`. The fused output includes the original observations, per-slot availability, available and total counts, one timestamp from the first supplied record, and `observation_type: SYNTHETIC`.

This implementation is record-level aggregation. It does not combine altitude or speed values, compare measurement covariance, synchronize asynchronous sensor clocks, associate observations spatially, or estimate an object state.

![Figure 3. Validation and assembly path for a fused synthetic record.](../diagrams/fusion_data_flow.png)

### Figure 3 caption

Fusion validates slot identity and schema, records which observation slots are present, and forwards the resulting record to decision-support modules.

## 12. Preliminary classification

`processing.classification.classify_fused_observations()` applies transparent rules:

- A malformed supplied sensor record produces `INVALID_INPUT_DATA`.
- Both supporting and contrary evidence produce `CONFLICTING_SENSOR_EVIDENCE`.
- Support without contrary evidence produces `SIMULATED_ACTIVITY_INDICATION`.
- Contrary evidence without support produces `NO_SIMULATED_ACTIVITY_INDICATION`.
- No usable evidence produces `INSUFFICIENT_DATA`.

For the current rules, a radar observation is supporting evidence. Positive RF, EO/IR, and acoustic flags are also supporting; a false RF flag, both false EO/IR flags, or a false acoustic event is contrary. Since the generator emits a radar record at every standard step, any contrary flag can combine with radar support to create a conflict. The output category is not a threat identity. `evidence_strength` is the arithmetic mean of supporting record confidence/quality fields, when present, and is explicitly not a probability.

![Figure 4. Preliminary rule-based evidence categorization.](../diagrams/classification_workflow.png)

### Figure 4 caption

Classifier validation, rule application, category selection, and interpretation boundary.

## 13. Simulated object tracking

`processing.tracking.SimulatedTrackManager` uses a non-empty radar `object_id` to associate observations across successive steps. It assigns an internal sequential `TRACK-nnnn` ID and stores radar timestamps and observation IDs. Missing radar input increments missed steps for existing tracks. A radar record with no object ID is retained as unassociated and cannot establish a track. Other sensor records are not associated with radar tracks because no shared cross-sensor object identifier is supplied.

An identical radar observation repeated with the same ID and timestamp is ignored; changed content under that repeated key is rejected. Track snapshots do not estimate coordinates, velocity, or trajectory.

![Figure 5. Simulated track history and unassociated-input behavior.](../diagrams/simulated_tracking_workflow.png)

### Figure 5 caption

Track IDs are history containers keyed by a simulator-provided radar object ID. Missing association data stays unassociated.

## 14. Sensor health monitoring

`processing.sensor_health.assess_sensor_health()` checks synthetic input presence and whether each provided record passes schema/value validation. The report distinguishes `PRESENT`/`MISSING` from `VALID`/`INVALID`/`NOT_CHECKED` and summarizes the record set as `READY`, `DEGRADED`, or `INVALID_INPUTS`. `hardware_health` is always `NOT_ASSESSED`.

![Figure 6. Input availability and validation summary.](../diagrams/sensor_health_architecture.png)

### Figure 6 caption

The health function measures data-input condition only and does not indicate hardware condition.

## 15. Software implementation

The implementation uses Python 3.10 and a modular folder layout. Standard-library modules implement pseudo-random generation, timestamps, data structures, validation, profiling, and benchmarking. Streamlit provides the dashboard; Pandas prepares tables and summaries; Plotly creates interactive charts; Matplotlib renders the static report figure. These uses are consistent with the cited library documentation [2]–[10].

The dashboard data service calls the existing processing functions rather than duplicating their logic. `main.py` provides a console demonstration for a one-step scenario. Requirements are listed in `requirements.txt`.

![Figure 7. Python module and package relationships.](../diagrams/software_module_architecture.png)

### Figure 7 caption

Implemented modules and primary dependency direction, including the test and analysis entry points.

## 16. Dashboard design

The Streamlit dashboard contains six sidebar-selected views: System Overview, Sensor Monitoring, Classification, Track Monitoring, System Health, and Analytics. Scenario controls accept a seed and step count and allow a scenario to be generated or reproduced. A refresh button reruns the current view. Session state retains the scenario and optional adjacent-seed comparison.

Analytics include per-step sensor availability, synthetic confidence/quality fields, preliminary category distribution, and a comparison of the current seed against the next integer seed. Every view is explicitly labeled as simulated. The Streamlit process was verified to start locally. Browser interaction and rendered appearance were not verified because the available browser automation helper could not initialize.

![Figure 8. Streamlit controls, service layer, and monitoring views.](../diagrams/dashboard_architecture.png)

### Figure 8 caption

Dashboard components consume scenario outputs through the data service; no sensor or control endpoint is shown because none is implemented.

## 17. Testing methodology

The test suite uses Python `unittest`. Tests verify individual sensor output validity; observation schema and range checks; missing and wrong-slot fusion inputs; seeded repeatability; classification categories and invalid inputs; track continuity, missed radar, missing object IDs and duplicate handling; health statuses; dashboard data-service assembly; benchmark output fields; and statistical counts.

Final run: **29 tests passed** (`Ran 29 tests`, `OK`). Python compilation of sensors, processing, dashboard, tests, and `main.py` completed without errors. The local Streamlit server startup printed a successful Uvicorn startup message and a local URL. Browser-level functionality remains an outstanding manual check.

## 18. Performance benchmarking

The benchmark runs `dashboard.data_service.build_scenario()` using seed 4242 at each size. One untimed warm-up precedes seven calls timed with `time.perf_counter()`. The tool reports average, minimum, and maximum duration. A separate scenario build is traced with `tracemalloc`, which measures traced Python allocations and not full process resident memory [4]. A `cProfile` sample is collected separately because profiler instrumentation changes elapsed time [3]. Reproducibility is checked by comparing two outputs for identical seed and size.

Recorded environment: CPython 3.10.0, 64-bit; platform string `Windows-10-10.0.26300-SP0`; processor string `Intel64 Family 6 Model 140 Stepping 1, GenuineIntel`; NumPy 2.2.6; Pandas 2.3.3; Plotly 7.2.0; Streamlit 1.65.0.

| Scenario steps | Repetitions | Average (s) | Minimum (s) | Maximum (s) | Peak traced memory (MiB) | Repeatable |
|---:|---:|---:|---:|---:|---:|:---:|
| 1 | 7 | 0.000223 | 0.000145 | 0.000285 | 0.007 | Yes |
| 10 | 7 | 0.002446 | 0.001504 | 0.002990 | 0.063 | Yes |
| 50 | 7 | 0.014400 | 0.012206 | 0.017327 | 0.619 | Yes |
| 100 | 7 | 0.035659 | 0.030283 | 0.039466 | 1.833 | Yes |
| 200 | 7 | 0.094495 | 0.087101 | 0.123017 | 5.978 | Yes |

The full raw results are in [`performance_benchmark.csv`](performance_benchmark.csv) and [`performance_benchmark.json`](performance_benchmark.json). These measurements characterize this code, environment, seed, and run method; they are not throughput guarantees.

## 19. Statistical analysis

The descriptive run used seeds 10 through 19, with 50 steps for each seed. The exact values are available in [`simulation_statistics.csv`](simulation_statistics.csv) and [`simulation_statistics.json`](simulation_statistics.json).

| Measure | Result |
|---|---:|
| Scenarios / total steps | 10 / 500 |
| Sensor slots / observations present | 2,000 / 2,000 |
| Missing observations | 0 of 2,000 (0%) |
| Radar availability | 500/500 steps (100%) |
| RF availability | 500/500 steps (100%) |
| EO/IR availability | 500/500 steps (100%) |
| Acoustic availability | 500/500 steps (100%) |
| `CONFLICTING_SENSOR_EVIDENCE` | 416/500 (83.2%) |
| `SIMULATED_ACTIVITY_INDICATION` | 84/500 (16.8%) |
| Same-ID adjacent radar pairs | 490/490 (100%) |

![Figure 9. Descriptive availability and classification counts from the seeded runs.](../diagrams/simulation_statistics.png)

### Figure 9 caption

Descriptive outcomes from the configured simulator. Full availability and track continuity follow from the generator’s fixed behavior.

## 20. Results and discussion

The test suite supports the implemented data-contract and decision-support behavior, including expected failure paths. Seeded data generation is repeatable within the tested environment and code version. Benchmark execution time and traced allocation increase with scenario length. The profile identifies deep-copy operations on growing track-history snapshots as the largest cumulative cost at the profiled 200-step size.

The conflict result needs careful interpretation. The classifier always treats a radar observation as support. In the standard generator a radar observation exists at every step. RF, EO/IR, and acoustic booleans are sampled independently; their negative states add contrary evidence. If one or more such negative indications occur alongside radar support, the rule returns `CONFLICTING_SENSOR_EVIDENCE`. Thus the 416/500 count describes a frequently triggered rule under this generator. It does not mean that 83.2% of real detections disagree, nor that the simulator has measured false alarms. The results are not post-adjusted.

The zero missing-input count also reflects design: the default scenario generator always creates all four modalities. Separate tests confirm behavior when records are omitted or malformed. Similarly, the 100% same-ID continuity follows from one constant radar object ID per generated run; it does not validate real tracking performance.

## 21. Limitations

Sensor fields are pseudo-random samples, with no physical sensor model, environmental effects, data latency, measurement covariance, signal waveform, image, audio, ground truth, or calibrated reliability. Fusion aggregates records but does not estimate a physical state. Classification is a transparent heuristic. Track association uses a stable simulator key supplied to radar only. Health checks payloads rather than hardware. Browser-based dashboard usability has not been tested. Benchmark memory excludes allocations outside the Python tracing scope, and timing is machine-specific.

The project’s high-altitude setting is contextual only. No site-specific environmental parameter or performance correction is encoded. A more detailed list and future proposals are in [`limitations_and_future_work.md`](limitations_and_future_work.md).

## 22. Future improvements

Proposed work includes richer documented synthetic scenario populations with configurable dropout and correlated evidence; explicit synthetic labels for rule testing; improved category semantics; more memory-efficient track snapshots; scenario export; systematic browser and viewport verification; and a sourced environmental assumptions review before any Eastern Ladakh effects are modeled. These proposals are not current capabilities.

## 23. Conclusion

HIMALAYAN SHIELD demonstrates a complete educational software path from seeded synthetic sensor-style observations to validation, record-level fusion, explainable preliminary categories, history-only simulated tracks, input-health summaries, dashboard visualizations, automated tests, and reproducible measurements. Verification supports those software behaviors within the tested environment. The simulation statistics and performance figures are descriptive of this code and workload only. The system is not field-tested and has no real sensor or mitigation capability.

## 24. References

1. U.S. Government Accountability Office, *Science & Tech Spotlight: Counter-Drone Technologies*, GAO-22-105705, 15 March 2022. [Official GAO report page](https://www.gao.gov/products/gao-22-105705). Used for broad background on sensing and detection/mitigation categories; it is not an India-specific authority or system specification.
2. Python Software Foundation, *random — Generate pseudo-random numbers*, Python 3.10 documentation. [Documentation](https://docs.python.org/3.10/library/random.html). Describes seeded pseudo-random generation and reproducibility considerations.
3. Python Software Foundation, *The Python Profilers*, Python 3.10 documentation. [Documentation](https://docs.python.org/3.10/library/profile.html). Reference for deterministic profiling concepts and profiler overhead.
4. Python Software Foundation, *tracemalloc — Trace memory allocations*, Python 3.10 documentation. [Documentation](https://docs.python.org/3.10/library/tracemalloc.html). Describes traced Python allocations and peak-memory API.
5. Streamlit, *Session State*. [API documentation](https://docs.streamlit.io/develop/api-reference/caching-and-state/st.session_state). Reference for session-scoped dashboard data.
6. Streamlit, *streamlit run*. [CLI documentation](https://docs.streamlit.io/develop/api-reference/cli/run). Reference for launching the dashboard application.
7. The pandas development team, *Getting started*. [Documentation](https://pandas.pydata.org/pandas-docs/stable/getting_started/). Reference for DataFrame-based tabular data handling.
8. Plotly, *Python Graphing Library*. [Documentation](https://plotly.com/python/). Reference for the dashboard charts.
9. NumPy Developers, *NumPy documentation*. [Documentation](https://numpy.org/doc/stable/). Dependency reference; NumPy is not used for a sensor-performance model in this prototype.
10. Matplotlib Development Team, *Matplotlib documentation*. [Documentation](https://matplotlib.org/stable/). Reference for generating static engineering diagrams and the descriptive statistics figure.
