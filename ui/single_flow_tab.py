"""Interactive single-flow scoring with class-conditional baselines."""

import pandas as pd
import streamlit as st

from src.preprocessing import prepare_features
from ui.common import TriageThresholds, triage_priority
from ui.components import render_how_it_works, render_result_card
from ui.data import load_baselines

_DEFAULT_VALUES = {
    "proto": "tcp",
    "service": "-",
    "state": "FIN",
    "dur": 0.05,
    "sbytes": 512,
    "dbytes": 256,
    "rate": 45.0,
}
_NORMAL_PRESET = {
    "proto": "tcp",
    "service": "http",
    "state": "FIN",
    "dur": 0.12,
    "sbytes": 1200,
    "dbytes": 4500,
    "rate": 35.0,
}
_SUSPICIOUS_PRESET = {
    "proto": "udp",
    "service": "dns",
    "state": "INT",
    "dur": 0.00001,
    "sbytes": 114,
    "dbytes": 0,
    "rate": 100000.0,
}

_PROTO_OPTIONS = ["tcp", "udp", "arp", "ospf"]
_SERVICE_OPTIONS = ["-", "http", "dns", "ftp", "smtp", "ssh"]
_STATE_OPTIONS = ["FIN", "INT", "CON", "REQ", "RST"]


def _init_state() -> None:
    if "preset_data" not in st.session_state:
        st.session_state.preset_data = _DEFAULT_VALUES.copy()
    if "preset_version" not in st.session_state:
        st.session_state.preset_version = 0
    if "baseline_profile" not in st.session_state:
        st.session_state.baseline_profile = "Normal"


def render_single_flow_tab(
    config: dict, model, thresholds: TriageThresholds
) -> None:
    """Render the single-flow scoring tab."""
    _init_state()
    baselines = load_baselines(
        config["paths"]["raw_train"],
        tuple(config["schema"]["numeric_cols"]),
    )

    with st.container(border=True):
        st.markdown("#### Quick Presets")
        p1, p2, _ = st.columns([1, 1, 2])
        if p1.button("🟢 Normal Web Flow", width="stretch"):
            st.session_state.preset_data = _NORMAL_PRESET.copy()
            st.session_state.baseline_profile = "Normal"
            st.session_state.preset_version += 1
        if p2.button("🔴 Suspicious Burst", width="stretch"):
            st.session_state.preset_data = _SUSPICIOUS_PRESET.copy()
            st.session_state.baseline_profile = "Attack"
            st.session_state.preset_version += 1

        preset = st.session_state.preset_data
        version = st.session_state.preset_version

        baseline_profile = st.radio(
            "Baseline profile for unlisted features",
            options=["Normal", "Attack"],
            horizontal=True,
            key="baseline_profile",
            help=(
                "Unlisted numeric features are filled from the median of normal or "
                "attack flows in the training split. Presets pick the matching baseline."
            ),
        )

        st.markdown("#### Flow Identity")
        col1, col2, col3 = st.columns(3)
        proto = col1.selectbox(
            "Protocol (proto)",
            _PROTO_OPTIONS,
            index=_PROTO_OPTIONS.index(preset["proto"]),
            key=f"proto_{version}",
        )
        service = col2.selectbox(
            "Service",
            _SERVICE_OPTIONS,
            index=_SERVICE_OPTIONS.index(preset["service"]),
            key=f"service_{version}",
        )
        state = col3.selectbox(
            "Connection State",
            _STATE_OPTIONS,
            index=_STATE_OPTIONS.index(preset["state"]),
            key=f"state_{version}",
        )

        st.markdown("#### Volume & Timing")
        c4, c5, c6, c7 = st.columns(4)
        dur = c4.number_input(
            "Duration (dur, s)",
            min_value=0.0,
            value=float(preset["dur"]),
            format="%.5f",
            key=f"dur_{version}",
        )
        sbytes = c5.number_input(
            "Source Bytes (sbytes)",
            min_value=0,
            value=int(preset["sbytes"]),
            step=1,
            key=f"sbytes_{version}",
        )
        dbytes = c6.number_input(
            "Dest Bytes (dbytes)",
            min_value=0,
            value=int(preset["dbytes"]),
            step=1,
            key=f"dbytes_{version}",
        )
        rate = c7.number_input(
            "Packet Rate (rate)",
            min_value=0.0,
            value=float(preset["rate"]),
            step=1.0,
            key=f"rate_{version}",
        )

        score_clicked = st.button("Score Flow", type="primary")

    if score_clicked:
        baseline_key = "attack" if baseline_profile == "Attack" else "normal"
        baseline_label = f"{baseline_profile}-class median"
        row = dict(baselines[baseline_key])
        row.update(
            {
                "proto": proto,
                "service": service,
                "state": state,
                "dur": dur,
                "sbytes": sbytes,
                "dbytes": dbytes,
                "rate": rate,
            }
        )
        single_df = pd.DataFrame([row])
        X_single, _ = prepare_features(single_df, config, require_target=False)
        prob = float(model.predict_proba(X_single)[0, 1])
        pred = int(prob >= thresholds.alert)
        priority = triage_priority(prob, thresholds.high, thresholds.alert)
        render_result_card(
            prob,
            pred,
            priority,
            baseline_label,
            thresholds.alert,
            thresholds.high,
        )

    render_how_it_works()
