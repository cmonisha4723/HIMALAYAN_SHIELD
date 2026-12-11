# HIMALAYAN SHIELD — System Requirements

## 1. Purpose and system boundary

This specification describes the implemented educational software prototype for synthetic multi-sensor monitoring. It does not specify an operational CUAS deployment. All records originate from local simulation code; the system has no real sensor interfaces, communications link, mitigation component, or hardware-health interface.

## 2. Functional requirements

| ID | Requirement | Implementation and verification |
|---|---|---|
| FR-01 | Generate synthetic radar observations containing an observation ID, timestamp, simulated object ID, detection confidence, estimated altitude, and estimated speed. | `sensors/radar.py`; validated by unit tests. |
| FR-02 | Generate synthetic RF, EO/IR, and acoustic observations with their respective simulated event flags and quality/confidence values. | `sensors/rf_sensor.py`, `sensors/eo_ir.py`, `sensors/acoustic.py`; validated by unit tests. |
| FR-03 | Provide a common observation envelope, sensor-specific validation, and an explicit `SIMULATED` status. | `sensors/observation.py`; unit tests cover valid and malformed inputs. |
| FR-04 | Support seeded, repeatable scenarios with shared per-step timestamps and unique observation IDs. | `sensors/scenario.py`; repeatability tests and dashboard data-service tests. |
| FR-05 | Accept missing sensor inputs and create a fused synthetic record; reject malformed or wrong-slot inputs. | `processing/sensor_fusion.py`; tested for missing and invalid observations. |
| FR-06 | Produce a preliminary, explainable evidence category and supporting/contrary evidence lists. | `processing/classification.py`; tested with conflicting, missing, invalid, and generated observations. |
| FR-07 | Maintain history-only tracks using simulator-provided radar object IDs; handle missing IDs and duplicate observations. | `processing/tracking.py`; tested for continuity, missed steps, missing IDs, duplicates, and conflicting duplicate content. |
| FR-08 | Report input availability, validation status, and system-level input summary without claiming hardware health. | `processing/sensor_health.py`; `hardware_health` is `NOT_ASSESSED`; tested. |
| FR-09 | Display overview, sensor records, classifications, track history, health, charts, and seeded comparisons in a navigable dashboard. | `dashboard/interface.py` and `dashboard/data_service.py`; data-service tests and Streamlit server startup verified. Browser interaction has not been verified. |
| FR-10 | Measure scenario assembly timing, traced Python allocation peak, repeatability, and profiled call costs. | `processing/benchmark.py`; results in `performance_benchmark.csv` and `.json`. |
| FR-11 | Summarize availability, observation counts, category counts, missing frequency, and track continuity for selected seeds and steps. | `processing/statistics.py`; results in `simulation_statistics.csv` and `.json`. |

## 3. Non-functional requirements

| ID | Requirement | Implementation / evidence |
|---|---|---|
| NFR-01 | Simulation-only boundary must be clear in code and user-facing output. | Sensor docstrings, `SIMULATED` data flag, dashboard banner, reports, and README. |
| NFR-02 | Repeated seeded runs with the same code version and parameters should reproduce the same data. | `random.Random(seed)` plus fixed default synthetic start time; verified by tests and benchmark. Random streams can differ if generator implementation or call sequence changes. |
| NFR-03 | Modules should separate sensor generation, processing, dashboard rendering, and analysis. | `sensors/`, `processing/`, and `dashboard/` package structure. |
| NFR-04 | Invalid records should fail clearly at validation boundaries or be surfaced as invalid health/classification data. | `ObservationValidationError`, health status, and classifier status. |
| NFR-05 | Dashboard analytics should be readable on a laptop-sized display. | Streamlit wide layout, sidebar navigation, responsive columns and Plotly charts. Visual browser verification remains outstanding. |
| NFR-06 | Benchmark results must disclose environment and method and must be measured rather than asserted. | Benchmark JSON includes environment, per-run timings, repeatability, memory scope and cProfile entries. |
| NFR-07 | The system must not present synthetic outputs as field-validated performance. | Report and UI disclaimers; statistics include an interpretation limit. |

## 4. Explicit exclusions

The project does not implement real sensor access, geolocation, coordinate-based tracking, trajectory estimation, threat identification, operational response recommendations, jamming, weapon control, autonomous engagement, interception, or hardware status monitoring.

## 5. Acceptance checks

The final verification uses `python -m unittest discover -s tests -v`, a `compileall` check, a benchmark run, a synthetic statistics run, and a Streamlit server startup check. The last recorded suite had 29 passing tests. Browser navigation, chart rendering, and widget interaction have not been accepted as verified because browser automation could not be initialized.
