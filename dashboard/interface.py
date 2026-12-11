"""Streamlit dashboard for the synthetic HIMALAYAN SHIELD prototype."""

from pathlib import Path
import sys

PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.data_service import build_comparison, build_scenario


st.set_page_config(
    page_title="HIMALAYAN SHIELD | Simulation Monitor",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
:root { color-scheme: dark; }
.stApp { background: radial-gradient(ellipse at 78% 0%, #142d4c 0, #0b1728 42%, #07111f 100%); color: #e8eef7; }
[data-testid="stSidebar"] { background: #0a1524; border-right: 1px solid #203550; }
[data-testid="stHeader"] { background: rgba(7, 17, 31, .88); }
h1, h2, h3 { color: #f4f7fb; letter-spacing: .01em; }
.eyebrow { color: #5fd0c2; font-size: .74rem; font-weight: 700; letter-spacing: .16em; text-transform: uppercase; }
.sim-banner { background: #152e3b; border: 1px solid #28615f; color: #a9eee0; padding: .72rem 1rem; border-radius: 9px; margin: .5rem 0 1.1rem; font-size: .9rem; }
.panel { background: linear-gradient(145deg, rgba(20, 39, 62, .96), rgba(13, 28, 46, .96)); border: 1px solid #263e5b; border-radius: 12px; padding: 1rem 1.1rem; min-height: 125px; box-shadow: 0 8px 25px rgba(0,0,0,.14); }
.panel-label { color: #a9bad0; text-transform: uppercase; letter-spacing: .08em; font-size: .72rem; margin-bottom: .45rem; }
.panel-value { color: #f4f7fb; font-size: 1.5rem; line-height: 1.25; font-weight: 700; overflow-wrap: anywhere; }
.panel-note { color: #91a6bf; font-size: .82rem; margin-top: .35rem; }
.status-dot { color: #54d6b8; }
div[data-testid="stMetric"] { background: #12243a; border: 1px solid #263e5b; border-radius: 10px; padding: .8rem 1rem; }
div[data-testid="stMetricLabel"] { color: #a9bad0; }
div[data-testid="stMetricValue"] { color: #f4f7fb; }
.stButton button { border-radius: 8px; border: 1px solid #2c7480; background: #147c83; color: #fff; font-weight: 650; }
.stButton button:hover { border-color: #5fd0c2; background: #176c78; color: white; }
.stCaption, [data-testid="stCaptionContainer"] { color: #91a6bf; }
hr { border-color: #263e5b; }
</style>
""", unsafe_allow_html=True)


SENSOR_LABELS = {
    "radar": "Radar",
    "rf": "RF",
    "eo_ir": "EO / IR",
    "acoustic": "Acoustic",
}


def _panel(label, value, note=""):
    st.markdown(
        '<div class="panel"><div class="panel-label">{}</div><div class="panel-value">{}</div><div class="panel-note">{}</div></div>'.format(
            label, value, note
        ),
        unsafe_allow_html=True,
    )


def _latest():
    return st.session_state.simulation["records"][-1]


def _header(title, subtitle):
    st.markdown('<div class="eyebrow">HIMALAYAN SHIELD · ENGINEERING SIMULATION</div>', unsafe_allow_html=True)
    st.title(title)
    st.caption(subtitle)
    st.markdown(
        '<div class="sim-banner"><b>SIMULATED DATA ONLY</b> · Educational decision-support prototype. No real sensor inputs or hardware health assessment.</div>',
        unsafe_allow_html=True,
    )


def _sidebar():
    with st.sidebar:
        st.markdown('<div class="eyebrow">HIMALAYAN SHIELD</div>', unsafe_allow_html=True)
        st.markdown("## Simulation Monitor")
        st.caption("Multi-sensor synthetic observation prototype")
        page = st.radio(
            "Navigate",
            ["System Overview", "Sensor Monitoring", "Classification", "Track Monitoring", "System Health", "Analytics"],
            label_visibility="collapsed",
        )
        st.divider()
        st.markdown("### Scenario controls")
        seed = st.number_input("Random seed", min_value=0, max_value=2_147_483_647, value=42, step=1)
        steps = st.slider("Scenario steps", min_value=3, max_value=50, value=12)
        if st.button("Generate / reproduce scenario", use_container_width=True):
            try:
                st.session_state.simulation = build_scenario(int(seed), steps)
                st.session_state.comparison = None
                st.session_state.notice = "Scenario generated from seed {} ({} steps).".format(seed, steps)
            except (ValueError, TypeError) as exc:
                st.session_state.notice = "Scenario could not be generated: {}".format(exc)
        if st.button("Refresh display", use_container_width=True):
            st.rerun()
        st.caption("Repeating the same seed and step count reproduces the same scenario.")
        return page


def _overview():
    simulation = st.session_state.simulation
    fused, classification, health = _latest(), simulation["classifications"][-1], simulation["health_reports"][-1]
    _header("System Overview", "A synthetic multi-sensor monitoring and decision-support view.")
    if st.session_state.get("notice"):
        st.info(st.session_state.notice)
    st.markdown("### Current scenario")
    columns = st.columns(4)
    values = [
        ("Simulation status", "ACTIVE", "Seed {} · {} steps".format(simulation["seed"], simulation["steps"])),
        ("Available inputs", "{}/{}".format(fused["available_sensors"], fused["total_sensors"]), "Synthetic sensor records in latest step"),
        ("Preliminary category", classification["category"].replace("_", " "), "Rule-based evidence summary"),
        ("Simulated tracks", str(len(simulation["tracking_history"][-1]["tracks"])), "History association only"),
    ]
    for column, value in zip(columns, values):
        with column:
            _panel(*value)

    st.markdown("### Sensor snapshot")
    sensor_columns = st.columns(4)
    for column, (key, label) in zip(sensor_columns, SENSOR_LABELS.items()):
        status = fused["sensor_status"].get(key, "MISSING")
        with column:
            _panel(label, "● {}".format(status), "Input validation: {}".format(health["sensors"][key]["validation"]))
    st.caption("Latest observation timestamp: {} · All displayed records are simulated.".format(fused["timestamp"] or "unavailable"))


def _sensor_value_summary(key, item):
    fields = {
        "radar": ["object_id", "detection_confidence", "estimated_altitude_m", "estimated_speed_mps"],
        "rf": ["signal_detected", "signal_quality"],
        "eo_ir": ["visual_object_detected", "thermal_signature_detected", "classification_confidence"],
        "acoustic": ["sound_event_detected", "classification_confidence"],
    }
    return {field: item[field] for field in fields[key] if field in item}


def _sensor_monitoring():
    simulation = st.session_state.simulation
    fused = _latest()
    _header("Sensor Monitoring", "Latest synthetic observations with per-input availability and validation state.")
    columns = st.columns(2)
    for index, (key, label) in enumerate(SENSOR_LABELS.items()):
        item = fused["observations"].get(key)
        health = simulation["health_reports"][-1]["sensors"][key]
        with columns[index % 2]:
            st.markdown("#### {} · {}".format(label, health["availability"]))
            if item is None:
                st.warning("No observation supplied in the latest simulation step.")
            else:
                st.caption("{} · {} · {}".format(item["observation_id"], item["timestamp"], item["observation_status"]))
                st.json(_sensor_value_summary(key, item), expanded=True)
            st.caption("Validation: {} · Hardware state: NOT_ASSESSED".format(health["validation"]))

    rows = []
    for step, record in enumerate(simulation["records"], start=1):
        for key, label in SENSOR_LABELS.items():
            item = record["observations"].get(key)
            rows.append({
                "Step": step,
                "Sensor": label,
                "Available": item is not None,
                "Timestamp": record["timestamp"],
                "Observation ID": item.get("observation_id") if item else "—",
            })
    st.markdown("### Scenario observation log")
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


def _classification():
    simulation = st.session_state.simulation
    assessment = simulation["classifications"][-1]
    record = _latest()
    _header("Classification", "Transparent preliminary categorization of synthetic evidence; not threat identification.")
    _panel("Preliminary category", assessment["category"].replace("_", " "), assessment["assessment_type"].replace("_", " "))
    left, right = st.columns(2)
    with left:
        st.markdown("#### Supporting evidence")
        st.write(", ".join(SENSOR_LABELS.get(key, key) for key in assessment["supporting_sensors"]) or "None reported")
        st.markdown("#### Contrary evidence")
        st.write(", ".join(SENSOR_LABELS.get(key, key) for key in assessment["contrary_sensors"]) or "None reported")
    with right:
        st.markdown("#### Missing observations")
        missing = [SENSOR_LABELS[key] for key, item in record["observations"].items() if item is None]
        st.write(", ".join(missing) or "None in latest step")
        st.markdown("#### Invalid observations")
        invalid = [item["sensor"] for item in assessment["invalid_sensors"]]
        st.write(", ".join(invalid) or "None in latest step")
    if assessment["evidence_strength"] is None:
        st.metric("Descriptive evidence strength", "Not available")
    else:
        st.metric("Descriptive evidence strength", "{:.3f}".format(assessment["evidence_strength"]))
    st.info(assessment["evidence_strength_note"])
    st.caption(assessment["basis"])


def _track_monitoring():
    simulation = st.session_state.simulation
    snapshot = simulation["tracking_history"][-1]
    _header("Track Monitoring", "Simulated observation history linked only by simulator-provided object identifiers.")
    st.info(snapshot["tracking_basis"])
    tracks = snapshot["tracks"]
    if not tracks:
        st.warning("No simulated radar track has been established.")
        return
    table = [{
        "Track ID": track["track_id"],
        "Simulated object ID": track["simulated_object_id"],
        "First seen": track["first_seen"],
        "Last seen": track["last_seen"],
        "Missed steps": track["missed_steps"],
        "Radar observations": len(track["observation_history"]),
    } for track in tracks]
    st.dataframe(pd.DataFrame(table), use_container_width=True, hide_index=True)
    for track in tracks:
        with st.expander("{} · {} history records".format(track["track_id"], len(track["observation_history"]))):
            st.dataframe(pd.DataFrame(track["observation_history"]), use_container_width=True, hide_index=True)
    st.caption("No coordinates, speed history, or trajectory are inferred by this dashboard.")


def _system_health():
    health = st.session_state.simulation["health_reports"][-1]
    _header("System Health", "Input availability and schema validation for the latest synthetic simulation step.")
    metrics = st.columns(4)
    for column, (label, value) in zip(metrics, [
        ("Simulation input status", health["system_summary"]),
        ("Available inputs", "{}/{}".format(health["available_inputs"], health["total_inputs"])),
        ("Missing inputs", str(health["missing_inputs"])),
        ("Invalid inputs", str(health["invalid_inputs"])),
    ]):
        with column:
            st.metric(label, value)
    st.warning("Hardware health: NOT_ASSESSED. The prototype has no real sensor or hardware connections.")
    rows = []
    for key, values in health["sensors"].items():
        rows.append({"Input": SENSOR_LABELS[key], "Availability": values["availability"], "Validation": values["validation"], "Detail": values["detail"]})
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    st.caption(health["monitoring_scope"])


def _analytics():
    simulation = st.session_state.simulation
    _header("Analytics", "Descriptive statistics and repeatable synthetic scenario comparisons.")
    sensor_rows = []
    for step, record in enumerate(simulation["records"], start=1):
        for key, label in SENSOR_LABELS.items():
            sensor_rows.append({"Step": step, "Sensor": label, "Observation present": record["observations"].get(key) is not None})
    observations_df = pd.DataFrame(sensor_rows)
    st.markdown("### Observation availability by step")
    availability = observations_df.groupby(["Step", "Sensor"], as_index=False)["Observation present"].sum()
    chart = px.line(availability, x="Step", y="Observation present", color="Sensor", markers=True, template="plotly_dark")
    chart.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", legend_title_text="Simulated input")
    st.plotly_chart(chart, use_container_width=True)

    score_fields = {
        "radar": ("detection_confidence", "Detection confidence"),
        "rf": ("signal_quality", "Signal quality"),
        "eo_ir": ("classification_confidence", "Classification confidence"),
        "acoustic": ("classification_confidence", "Classification confidence"),
    }
    score_rows = []
    for step, record in enumerate(simulation["records"], start=1):
        for key, label in SENSOR_LABELS.items():
            item = record["observations"].get(key)
            if item is not None:
                field, score_label = score_fields[key]
                score_rows.append({
                    "Step": step,
                    "Sensor": label,
                    "Metric": score_label,
                    "Value": item[field],
                })
    scores = pd.DataFrame(score_rows)
    st.markdown("### Synthetic confidence and quality values")
    score_chart = px.line(scores, x="Step", y="Value", color="Sensor", line_dash="Metric", markers=True, template="plotly_dark")
    score_chart.update_yaxes(range=[0, 1], title="Synthetic value (0–1)")
    score_chart.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(score_chart, use_container_width=True)
    st.caption("Values are simulator-generated sensor confidence or quality fields; they are not calibrated performance measures.")

    distributions = pd.Series([item["category"].replace("_", " ") for item in simulation["classifications"]]).value_counts().rename_axis("Category").reset_index(name="Steps")
    st.markdown("### Preliminary category distribution")
    category_chart = px.bar(distributions, x="Category", y="Steps", color="Category", template="plotly_dark")
    category_chart.update_layout(showlegend=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(category_chart, use_container_width=True)
    st.caption("Classification labels summarize simulated observations and are not validated threat outcomes.")

    st.markdown("### Reproducible scenario comparison")
    st.caption("Compare the current seed with the next integer seed using the same number of steps.")
    if st.button("Run seed comparison", key="run_comparison"):
        try:
            st.session_state.comparison = build_comparison(simulation["seed"], simulation["steps"])
        except ValueError as exc:
            st.error("Comparison unavailable: {}".format(exc))
    comparison = st.session_state.get("comparison")
    if comparison:
        comparison_rows = []
        for run in comparison:
            counts = pd.Series([result["category"].replace("_", " ") for result in run["classifications"]]).value_counts()
            for category, count in counts.items():
                comparison_rows.append({"Seed": run["seed"], "Category": category, "Steps": int(count)})
        comparison_df = pd.DataFrame(comparison_rows)
        compare_chart = px.bar(comparison_df, x="Category", y="Steps", color="Seed", barmode="group", template="plotly_dark")
        compare_chart.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(compare_chart, use_container_width=True)
        st.dataframe(comparison_df, use_container_width=True, hide_index=True)


def main():
    if "simulation" not in st.session_state:
        st.session_state.simulation = build_scenario(seed=42, steps=12)
    if "comparison" not in st.session_state:
        st.session_state.comparison = None
    page = _sidebar()
    pages = {
        "System Overview": _overview,
        "Sensor Monitoring": _sensor_monitoring,
        "Classification": _classification,
        "Track Monitoring": _track_monitoring,
        "System Health": _system_health,
        "Analytics": _analytics,
    }
    pages[page]()


if __name__ == "__main__":
    main()
