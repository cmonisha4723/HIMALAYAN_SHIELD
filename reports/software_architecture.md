# HIMALAYAN SHIELD — Software Architecture

## 1. Architecture summary

The prototype is a modular, single-process Python application. Sensor modules generate dictionaries through a shared observation contract. A seeded scenario object coordinates random values, timestamps, and IDs. Processing modules validate and summarize those dictionaries. The dashboard data service assembles multi-step runs by calling the same processing modules; Streamlit renders the returned records and summaries.

![Figure 1. Implemented software module relationships.](../diagrams/software_module_architecture.png)

## 2. Package responsibilities

| Package / file | Responsibility | Key data or function |
|---|---|---|
| `sensors/scenario.py` | Seeded random source, synthetic clock progression, step-level observation generation. | `SimulationScenario` |
| `sensors/observation.py` | Shared data envelope, timestamp formatting, sensor schema/value validation. | `SyntheticObservation`, `make_observation()`, `validate_observation()` |
| `sensors/radar.py` | Synthetic radar-style observation. | `generate_radar_observation()` |
| `sensors/rf_sensor.py` | Synthetic RF signal flag and quality. | `generate_rf_observation()` |
| `sensors/eo_ir.py` | Synthetic visual and thermal flags. | `generate_eo_ir_observation()` |
| `sensors/acoustic.py` | Synthetic acoustic event flag. | `generate_acoustic_observation()` |
| `processing/sensor_fusion.py` | Validate expected sensor slots and wrap observations in a fused synthetic record. | `fuse_observations()` |
| `processing/classification.py` | Rule-based preliminary evidence categorization. | `classify_fused_observations()` |
| `processing/tracking.py` | Maintain radar observation history keyed by simulator `object_id`. | `SimulatedTrackManager` |
| `processing/sensor_health.py` | Report each synthetic input's presence and validation plus a system summary. | `assess_sensor_health()` |
| `dashboard/data_service.py` | Orchestrate a multi-step scenario and call existing processing functions. | `build_scenario()`, `build_comparison()` |
| `dashboard/interface.py` | Navigation, session state, cards, tables, and Plotly visualizations. | Streamlit entry point |
| `processing/benchmark.py` | Repeated timing, `tracemalloc` peak, repeatability check, `cProfile`. | `run_benchmark()` |
| `processing/statistics.py` | Aggregate descriptive measurements over selected seeds. | `analyze_scenarios()` |
| `main.py` | Console demonstration of one seeded step. | `main()` |

## 3. Observation and fusion data flow

1. `SimulationScenario` constructs a local `random.Random(seed)`, a synthetic UTC timestamp, and an ID counter. Each generated step advances the synthetic timestamp by one second.
2. Four sensor functions create records with sensor-specific fields and the common ID, timestamp, and `SIMULATED` status.
3. `make_observation()` validates every record before it is returned.
4. `fuse_observations()` verifies the sensor identity expected by each input slot, allows `None` for a missing sensor, and returns an `observation_type: SYNTHETIC` record containing counts, per-slot availability, timestamp, and original observation dictionaries.

Fusion in this version is record assembly and availability accounting. It does not perform a numerical state estimate, sensor weighting, geospatial co-registration, or probabilistic data association.

![Figure 2. Four synthetic sensor record types and their shared envelope.](../diagrams/sensor_observation_architecture.png)

![Figure 3. Fused record data flow and consumers.](../diagrams/fusion_data_flow.png)

## 4. Decision-support processing

### 4.1 Preliminary categorization

The classifier validates present observations and maps their boolean or confidence fields to supporting or contrary evidence. An invalid input takes precedence, then a mixed support/contrary set is classified as conflicting, then support-only or contrary-only categories are selected. If there is no usable evidence, the result is insufficient. Radar records are treated as supporting evidence because the simulator always creates a radar observation; this is a simulator rule, not object identification.

`evidence_strength` is the mean of confidence/quality values attached to supporting records. It is a descriptive summary only, not a probability or calibrated score.

![Figure 4. Implemented rule-based classification sequence.](../diagrams/classification_workflow.png)

### 4.2 Simulated tracking

`SimulatedTrackManager` validates present sensor records and associates radar records only when a non-empty simulator `object_id` exists. It assigns a sequential track ID, stores timestamps and radar observation IDs, and increments missed steps when radar is absent or cannot be linked. Identical record repeats are idempotent; the same ID and timestamp with changed content is rejected. Other sensor observations are not linked to a radar track because the generator does not provide a common cross-sensor object key. No coordinates or trajectories are computed.

![Figure 5. Implemented history-only track association.](../diagrams/simulated_tracking_workflow.png)

### 4.3 Input health

The health function reports `PRESENT` or `MISSING`, along with `VALID`, `INVALID`, or `NOT_CHECKED` validation. The aggregate status is `READY`, `DEGRADED`, or `INVALID_INPUTS`. Hardware health is always `NOT_ASSESSED` because no hardware is connected.

![Figure 6. Synthetic input health monitoring path.](../diagrams/sensor_health_architecture.png)

## 5. Dashboard architecture

The Streamlit UI owns session-held scenario data and user controls. When a user requests a new or reproduced scenario, the UI calls `dashboard.data_service.build_scenario(seed, steps)`. That service loops over the scenario generator and invokes fusion, classification, track management, and health monitoring. The interface renders overview, sensor details, classifications, track history, input health, availability/category charts, and adjacent-seed comparisons. It does not copy the processing rules into the UI.

![Figure 7. Dashboard controls and rendering components.](../diagrams/dashboard_architecture.png)

## 6. Benchmark and statistical data paths

`processing.benchmark` calls the dashboard data service at multiple step counts. Timed repetitions use `time.perf_counter()`, peak Python allocations use `tracemalloc`, and `cProfile` is run separately so profiler overhead is not mixed with the timing samples. `processing.statistics` executes selected seed/step runs and counts sensor availability, categories, missing sensor slots, and consecutive same-ID radar pairs.

## 7. Dependencies

Runtime and report dependencies are declared in `requirements.txt`: NumPy, Pandas, Plotly, Streamlit, and Matplotlib. The current core simulator relies primarily on the Python standard library; Pandas/Plotly/Streamlit support the dashboard and Matplotlib creates static report diagrams.
