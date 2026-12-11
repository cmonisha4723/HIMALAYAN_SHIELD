"""Generate high-resolution architecture and data-flow diagrams for the report."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


ROOT = Path(__file__).resolve().parent
BG = "#081526"
FG = "#eaf1f8"
MUTED = "#a9bbcf"
EDGE = "#8ea9c5"
COLORS = {
    "sensors": "#174d69",
    "data": "#17615d",
    "processing": "#3d467c",
    "dashboard": "#754c69",
    "human": "#785e2f",
    "note": "#28384c",
}


def _node(ax, item):
    x, y, width, height = item["box"]
    patch = FancyBboxPatch(
        (x, y), width, height,
        boxstyle="round,pad=0.03,rounding_size=0.12",
        linewidth=1.15, edgecolor="#5e7894", facecolor=COLORS[item.get("kind", "note")],
    )
    ax.add_patch(patch)
    ax.text(x + width / 2, y + height * .69, item["title"], ha="center", va="center",
            color=FG, fontsize=item.get("title_size", 11), weight="bold", wrap=True)
    ax.text(x + width / 2, y + height * .34, item.get("body", ""), ha="center", va="center",
            color=MUTED, fontsize=item.get("body_size", 8.3), wrap=True, linespacing=1.25)


def _arrow(ax, nodes, source, target, label=None, curve=0.0):
    x1, y1, w1, h1 = nodes[source]["box"]
    x2, y2, w2, h2 = nodes[target]["box"]
    start = (x1 + w1 / 2, y1 + h1 / 2)
    end = (x2 + w2 / 2, y2 + h2 / 2)
    arrow = FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=13,
                            linewidth=1.35, color=EDGE,
                            connectionstyle="arc3,rad={}".format(curve),
                            shrinkA=35, shrinkB=35, zorder=1)
    ax.add_patch(arrow)
    if label:
        mid_x, mid_y = (start[0] + end[0]) / 2, (start[1] + end[1]) / 2
        ax.text(mid_x, mid_y + .12, label, fontsize=7.2, color=FG,
                ha="center", va="center", bbox={"facecolor": BG, "edgecolor": "none", "pad": 1.5})


def diagram(filename, title, subtitle, nodes, edges, footer="IMPLEMENTED SYNTHETIC PROTOTYPE · NO REAL SENSOR CONNECTIONS"):
    fig, ax = plt.subplots(figsize=(15, 8.6), facecolor=BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 9)
    ax.axis("off")
    ax.text(.45, 8.55, title, color=FG, fontsize=21, weight="bold", va="center")
    ax.text(.48, 8.08, subtitle, color=MUTED, fontsize=10, va="center")
    for source, target, *rest in edges:
        _arrow(ax, nodes, source, target, *(rest or [None]))
    for item in nodes.values():
        _node(ax, item)
    ax.plot([.45, 14.55], [.55, .55], color="#263d56", linewidth=.8)
    ax.text(.48, .28, footer, color="#77d4c7", fontsize=8, weight="bold", va="center")
    fig.savefig(ROOT / filename, dpi=220, facecolor=BG, bbox_inches="tight")
    plt.close(fig)


def generate():
    diagram(
        "system_architecture.png", "HIMALAYAN SHIELD | System Architecture",
        "Conceptual monitoring pipeline implemented with seeded synthetic scenarios",
        {
            "scenario": {"box": (.5, 5.8, 2.7, 1.25), "title": "Scenario engine", "body": "Seeded Python RNG\nSynthetic time and IDs", "kind": "data"},
            "sensors": {"box": (3.7, 5.8, 3.0, 1.25), "title": "Four sensor simulators", "body": "Radar · RF · EO/IR · Acoustic", "kind": "sensors"},
            "contract": {"box": (7.15, 5.8, 3.0, 1.25), "title": "Observation contract", "body": "Common IDs, timestamps, validation\nSIMULATED records", "kind": "data"},
            "fusion": {"box": (7.15, 3.65, 3.0, 1.25), "title": "Sensor fusion", "body": "Input slots, availability, fused record", "kind": "processing"},
            "decision": {"box": (3.7, 1.65, 3.0, 1.45), "title": "Decision-support modules", "body": "Preliminary evidence category\nHistory-only tracks · Input health", "kind": "processing"},
            "dashboard": {"box": (7.15, 1.65, 3.0, 1.45), "title": "Streamlit dashboard", "body": "Monitoring panels · Plotly analytics\nPandas tables", "kind": "dashboard"},
            "human": {"box": (11.0, 1.65, 3.0, 1.45), "title": "Human reviewer", "body": "Views simulated summaries\nNo automated response", "kind": "human"},
        },
        [("scenario", "sensors"), ("sensors", "contract"), ("contract", "fusion"),
         ("fusion", "decision"), ("decision", "dashboard"), ("dashboard", "human")],
    )

    diagram(
        "sensor_observation_architecture.png", "Four-Sensor Observation Architecture",
        "Each simulator emits one validated synthetic dictionary using the shared observation envelope",
        {
            "radar": {"box": (.55, 5.45, 3.0, 1.45), "title": "Radar simulator", "body": "object_id · altitude · speed\ndetection_confidence", "kind": "sensors"},
            "rf": {"box": (4.0, 5.45, 3.0, 1.45), "title": "RF simulator", "body": "signal_detected\nsignal_quality", "kind": "sensors"},
            "eo": {"box": (7.45, 5.45, 3.0, 1.45), "title": "EO/IR simulator", "body": "visual / thermal booleans\nclassification_confidence", "kind": "sensors"},
            "ac": {"box": (10.9, 5.45, 3.0, 1.45), "title": "Acoustic simulator", "body": "sound_event_detected\nclassification_confidence", "kind": "sensors"},
            "envelope": {"box": (3.0, 2.75, 9.0, 1.6), "title": "SyntheticObservation envelope", "body": "observation_id · sensor · timestamp · sensor-specific values · observation_status = SIMULATED\nSeeded scenarios use a shared UTC timestamp per step and unique observation IDs", "kind": "data", "title_size": 13, "body_size": 9},
        },
        [("radar", "envelope"), ("rf", "envelope"), ("eo", "envelope"), ("ac", "envelope")],
    )

    diagram(
        "fusion_data_flow.png", "Multi-Sensor Fusion Data Flow",
        "Fusion validates input slots and records availability; it does not estimate a common physical state",
        {
            "raw": {"box": (.55, 5.5, 3.0, 1.4), "title": "Sensor dictionaries", "body": "0–4 observations\nmissing inputs may be None", "kind": "sensors"},
            "validate": {"box": (4.15, 5.5, 3.0, 1.4), "title": "Slot validation", "body": "Expected sensor ID\nSchema and value ranges", "kind": "processing"},
            "fuse": {"box": (7.75, 5.5, 3.0, 1.4), "title": "fuse_observations", "body": "Observations mapping\nSensor availability and counts", "kind": "processing"},
            "record": {"box": (11.35, 5.5, 3.0, 1.4), "title": "Synthetic fused record", "body": "timestamp · type · status\nobservations dictionary", "kind": "data"},
            "outputs": {"box": (4.15, 2.45, 7.9, 1.5), "title": "Downstream consumers", "body": "Classification · SimulatedTrackManager · assess_sensor_health · Dashboard", "kind": "dashboard"},
        },
        [("raw", "validate"), ("validate", "fuse"), ("fuse", "record"), ("record", "outputs")],
    )

    diagram(
        "classification_workflow.png", "Preliminary Classification Workflow",
        "Rule-based evidence summary over validated synthetic observations; no object or threat identification",
        {
            "input": {"box": (.6, 5.55, 2.65, 1.35), "title": "Synthetic fused record", "body": "Four slots may be present\nor missing", "kind": "data"},
            "validate": {"box": (3.75, 5.55, 2.65, 1.35), "title": "Validate each input", "body": "Expected sensor identity\nSchema and numeric bounds", "kind": "processing"},
            "rules": {"box": (6.9, 5.55, 2.65, 1.35), "title": "Apply sensor rules", "body": "Support / contrary evidence\nTrack missing and invalid", "kind": "processing"},
            "category": {"box": (10.05, 5.55, 4.1, 1.35), "title": "Preliminary category", "body": "Invalid · Conflicting · Activity indication\nNo indication · Insufficient data", "kind": "dashboard"},
            "strength": {"box": (3.25, 2.65, 3.4, 1.35), "title": "Evidence strength", "body": "Mean of supporting confidence / quality values\nDescriptive only; not a probability", "kind": "note"},
            "limits": {"box": (7.55, 2.65, 4.1, 1.35), "title": "Interpretation limit", "body": "Rule-based simulated indication\nNot real-world threat identification", "kind": "human"},
        },
        [("input", "validate"), ("validate", "rules"), ("rules", "category"), ("category", "strength"), ("category", "limits")],
    )

    diagram(
        "simulated_tracking_workflow.png", "Simulated Observation Tracking Workflow",
        "Radar-only association by simulator object_id; history records timestamps and observation IDs",
        {
            "input": {"box": (.55, 5.5, 2.7, 1.4), "title": "Fused step", "body": "Radar may be absent\nvalidate present sensor slots", "kind": "data"},
            "dedupe": {"box": (3.75, 5.5, 2.7, 1.4), "title": "Duplicate check", "body": "Same ID + timestamp + content\nignored idempotently", "kind": "processing"},
            "id": {"box": (6.95, 5.5, 2.7, 1.4), "title": "Association key", "body": "Simulator radar object_id\nrequired for track linkage", "kind": "processing"},
            "track": {"box": (10.15, 5.5, 3.9, 1.4), "title": "Track history", "body": "TRACK-nnnn · timestamps · observation IDs\nmissed steps", "kind": "data"},
            "missing": {"box": (1.2, 2.45, 3.4, 1.35), "title": "Missing radar / object_id", "body": "No association; existing tracks\nrecord a missed step", "kind": "note"},
            "notlinked": {"box": (5.0, 2.45, 3.7, 1.35), "title": "Other sensor readings", "body": "Logged as unassociated when no\nshared object ID exists", "kind": "sensors"},
            "boundary": {"box": (9.2, 2.45, 3.8, 1.35), "title": "Explicit boundary", "body": "No coordinate or trajectory\nestimation", "kind": "human"},
        },
        [("input", "dedupe"), ("dedupe", "id"), ("id", "track"), ("input", "missing", None, .1), ("track", "notlinked", None, .1), ("track", "boundary")],
    )

    diagram(
        "sensor_health_architecture.png", "Sensor Input Health Monitoring",
        "Health means synthetic input availability and schema validity, not sensor hardware condition",
        {
            "inputs": {"box": (.7, 5.4, 3.0, 1.45), "title": "Fused observation slots", "body": "Radar · RF · EO/IR · Acoustic\nrecord may contain None", "kind": "data"},
            "check": {"box": (4.3, 5.4, 3.0, 1.45), "title": "Per-slot assessment", "body": "Presence: PRESENT / MISSING\nValidation: VALID / INVALID / NOT_CHECKED", "kind": "processing", "body_size": 7.5},
            "summary": {"box": (7.9, 5.4, 3.0, 1.45), "title": "System summary", "body": "READY · DEGRADED\nINVALID_INPUTS", "kind": "dashboard"},
            "hardware": {"box": (11.5, 5.4, 2.8, 1.45), "title": "Hardware health", "body": "NOT_ASSESSED\nNo hardware interfaces", "kind": "human"},
            "display": {"box": (4.1, 2.45, 7.4, 1.35), "title": "Dashboard / reports", "body": "Input status and validation details, with monitoring scope stated explicitly", "kind": "dashboard"},
        },
        [("inputs", "check"), ("check", "summary"), ("summary", "hardware"), ("summary", "display")],
    )

    diagram(
        "software_module_architecture.png", "Software Module Architecture",
        "Import and call relationships from the implemented Python project",
        {
            "entry": {"box": (0.55, 5.6, 2.65, 1.4), "title": "Entry points", "body": "main.py · Streamlit command", "kind": "human"},
            "dashboard": {"box": (3.65, 5.6, 2.65, 1.4), "title": "dashboard/interface.py", "body": "Navigation · panels · charts", "kind": "dashboard", "title_size": 10},
            "service": {"box": (6.75, 5.6, 2.65, 1.4), "title": "dashboard/data_service.py", "body": "Seeded scenario assembly", "kind": "dashboard", "title_size": 9.2},
            "processing": {"box": (9.85, 5.6, 4.0, 1.4), "title": "processing/", "body": "Fusion · classification · tracking\nSensor health · benchmark · statistics", "kind": "processing", "body_size": 7.6},
            "sensors": {"box": (10.0, 2.55, 3.8, 1.4), "title": "sensors/", "body": "Scenario · four simulators\nobservation.py contract", "kind": "sensors"},
            "contract": {"box": (5.65, 2.55, 3.6, 1.4), "title": "Observation validation", "body": "make_observation()\nvalidate_observation()", "kind": "data"},
            "analysis": {"box": (.55, 2.55, 4.4, 1.4), "title": "Analysis utilities", "body": "benchmark.py and statistics.py\ncall the dashboard scenario service", "kind": "note", "body_size": 8},
            "tests": {"box": (5.75, .85, 7.7, 1.0), "title": "tests/", "body": "Foundation · decision support · dashboard data service · performance and robustness", "kind": "note", "title_size": 10, "body_size": 7.5},
        },
        [("entry", "dashboard"), ("entry", "processing"), ("entry", "sensors"),
         ("dashboard", "service"), ("service", "processing"),
         ("service", "sensors"), ("processing", "sensors"), ("sensors", "contract"),
         ("processing", "contract"), ("analysis", "service"), ("tests", "processing")],
    )

    diagram(
        "dashboard_architecture.png", "Streamlit Dashboard Architecture",
        "User controls and visualizations operate on session-held seeded synthetic scenarios",
        {
            "user": {"box": (.55, 5.55, 2.8, 1.4), "title": "Dashboard user", "body": "Navigation · seed · step count\nGenerate / reproduce · refresh", "kind": "human"},
            "ui": {"box": (3.85, 5.55, 3.0, 1.4), "title": "Streamlit interface", "body": "System · Sensors · Classification\nTracks · Health · Analytics", "kind": "dashboard"},
            "service": {"box": (7.35, 5.55, 3.0, 1.4), "title": "Dashboard data service", "body": "Builds scenario through existing\nprocessing modules", "kind": "processing"},
            "session": {"box": (10.85, 5.55, 3.3, 1.4), "title": "Session state", "body": "Seeded records · assessments\ntrack and health snapshots", "kind": "data"},
            "visual": {"box": (2.15, 2.35, 3.25, 1.4), "title": "Monitoring views", "body": "Status panels · observations\nclassification · track history", "kind": "dashboard"},
            "analytics": {"box": (6.0, 2.35, 3.25, 1.4), "title": "Analytics views", "body": "Pandas summaries\nPlotly charts and seed comparison", "kind": "dashboard"},
            "safety": {"box": (9.85, 2.35, 3.0, 1.4), "title": "Scope boundary", "body": "Simulated inputs only\nNo control or engagement path", "kind": "human"},
        },
        [("user", "ui"), ("ui", "service"), ("service", "session"), ("session", "visual"),
         ("session", "analytics"), ("ui", "safety")],
    )


if __name__ == "__main__":
    generate()
