# HIMALAYAN SHIELD — Limitations and Future Work

## 1. Implemented boundary

The current prototype is a local Python simulation and dashboard. It generates four sensor-style record types, validates their common envelope, aggregates them, produces a rule-based evidence summary, tracks synthetic radar records by their generated object ID, reports input validity, and visualizes the generated results. No external system is connected.

## 2. Known limitations

### 2.1 Synthetic sensor model

The sensor functions sample bounded values and booleans from Python's pseudo-random generator. They do not model radar propagation, RF protocol properties, camera imagery, acoustic waveforms, environmental noise, sensor calibration, detection probability, false-alarm processes, latency, or correlated errors. The `estimated_altitude_m` and `estimated_speed_mps` fields are generated values, not measurements.

### 2.2 Fusion and classification

Fusion assembles input records and availability status; it does not estimate a common target state. The classifier uses hand-written rules. Radar observation presence is treated as supporting evidence, RF/EO-IR/acoustic false flags as contrary evidence, and mixed evidence as a conflict. This rule explains the reported conflict rate. No learned classifier, independent ground truth, calibration study, or validation dataset is present.

The 83.2% conflicting-evidence rate in the Phase 4 sample comes from 416 of 500 synthetic steps. The radar simulator emits a radar observation at every step, and the classifier counts that observation as supporting evidence. For the same step, any false RF signal flag, both-false EO/IR flags, or false acoustic event adds contrary evidence. Because booleans are randomly generated, a step often contains both support and contrary evidence and is labeled conflicting. This rate is not a detection error or real-world conflict rate. It should not be reduced by changing results after measurement; a future model should first define the intended evidence semantics and a separately documented synthetic scenario population.

### 2.3 Tracking

The scenario supplies one constant synthetic radar object ID per run, so observed continuity is built into the simulator. Other sensor records have no cross-modal association key. The manager retains old tracks and records missed steps; it does not implement track deletion, merging, splitting, target identity, position, velocity estimation, or trajectory prediction.

### 2.4 Health and operations

Health monitoring checks record presence and schema/value validity only. It cannot establish whether hardware, power, networking, sensor alignment, or communications are healthy. It does not connect to real equipment. There are no operational warnings, mitigation controls, or response commands.

### 2.5 Dashboard and usability verification

The Streamlit process has started successfully in a local startup check. Browser-level verification of navigation, buttons, rendered charts, laptop layout, and missing-data presentation was not completed because the available Computer Use helper failed initialization. Those UI behaviors require manual verification in a browser.

### 2.6 Performance measurement

Timing is specific to the recorded Python version and machine. `tracemalloc` measures traced Python allocations, not total process resident memory or all native-library allocations. The profile indicates that detached deep copies of accumulated track history dominate cumulative work at the largest measured scenario size. The benchmark covered up to 200 steps, not the full dashboard input maximum of 50 under a visually interactive test or a 500-step maximum accepted by the data service.

## 3. Future work proposals

These items are proposals and are not implemented:

1. Define a more explicit synthetic scenario model with documented event prevalence, correlated/uncorrelated sensors, missed detections, delayed records, and dropout controls.
2. Define a sensor evidence taxonomy before revising classifier rules; create deterministic labeled synthetic cases and evaluate rule behavior against those labels.
3. Separate immutable compact track snapshots from cumulative history to reduce copy costs while retaining an auditable history view.
4. Add configurable, synthetic object IDs to sensor records only when scenario generation explicitly models shared object association. Continue to avoid inferring association when the key is absent.
5. Add scenario-level error injection and recovery tests for malformed timestamp sequences, duplicate IDs, missing modalities, and delayed observations.
6. Perform manual or supported browser-driven checks of every dashboard page and interaction. Record the tested browser, viewport, seed, and visible outputs.
7. Add export of selected simulated run records and reports, with explicit simulation labels and no external data connections.
8. Add engineering design review of Eastern Ladakh environmental assumptions before any environmental parameters are modeled. This project currently encodes no site-specific weather, altitude-dependent sensor performance, terrain masking, or communications behavior.

## 4. Non-goals

Future work within this educational project does not include real sensor integration, operational jamming, weapon control, autonomous engagement, or interception logic.
