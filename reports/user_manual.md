# HIMALAYAN SHIELD — User Manual

## 1. Purpose and safety boundary

This application is an educational synthetic monitoring prototype. All generated observations are simulated. The dashboard has no connection to real sensors and does not identify real aircraft, assess a real threat, assess hardware health, or command any response.

## 2. Requirements

- Windows with Python 3.10 or a compatible Python version allowed by `requirements.txt`.
- The project virtual environment `cuas_env` is recommended.
- Dependencies installed from `requirements.txt`.

Install or update project dependencies from the project root:

```powershell
.\cuas_env\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## 3. Start the dashboard

From `F:\HIMALAYAN_SHIELD`:

```powershell
python -m streamlit run dashboard/interface.py
```

Streamlit prints a local address, typically `http://localhost:8501`. Open that address in a browser. Stop the local server with `Ctrl+C` in the terminal.

## 4. Navigation and scenario controls

The sidebar contains six views: System Overview, Sensor Monitoring, Classification, Track Monitoring, System Health, and Analytics. Choose an integer random seed and a scenario length between 3 and 50 steps. Select **Generate / reproduce scenario** to build the run. The same seed and step count reproduce the same scenario within this code version. **Refresh display** reruns the view while retaining the session scenario.

The Analytics page provides a scenario comparison between the current seed and the next integer seed. Select **Run seed comparison**. This is a reproducible comparison of synthetic outputs, not a test of field performance.

## 5. Dashboard views

| View | Contents |
|---|---|
| System Overview | Latest-step simulation status, available input count, preliminary category, track count, and sensor snapshot. |
| Sensor Monitoring | The latest radar, RF, EO/IR, and acoustic record fields; validation status; and scenario observation log. A missing record is displayed as unavailable. |
| Classification | Preliminary category, supporting/contrary sensors, missing/invalid records, and descriptive evidence strength. Evidence strength is not a probability. |
| Track Monitoring | Track IDs, simulator object IDs, first/last observation timestamps, missed steps, and radar observation IDs. Coordinates and trajectories are not computed. |
| System Health | Synthetic input availability and validation. Hardware health remains `NOT_ASSESSED`. |
| Analytics | Observation availability by step, simulated confidence/quality fields, category distribution, and adjacent-seed category comparison. |

## 6. Console demonstration

Run the one-step console output from the project root:

```powershell
python main.py
```

## 7. Tests and reproducibility reports

Run the unit tests:

```powershell
python -m unittest discover -s tests -v
```

Generate timing and memory measurements:

```powershell
python -m processing.benchmark --sizes 1 10 50 100 200 --repeats 7 --seed 4242
```

Generate descriptive statistics and a static plot:

```powershell
python -m processing.statistics --seeds 10 11 12 13 14 15 16 17 18 19 --steps 50
```

Benchmark and statistical outputs are written under `reports/`; the static statistic chart is written under `diagrams/`.

## 8. Interpretation

Generated fields and summary categories describe only simulator rules and selected seeds. The default generator supplies all four observations at each step. The observed zero missing frequency in the sample is therefore a property of the generator, not evidence of sensor reliability. Categories are evidence summaries, not real-world threat classifications or validated probabilities.
