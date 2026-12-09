"""Sidebar badge, model metrics, and triage threshold controls."""

import streamlit as st

from ui.common import TriageThresholds
from ui.components import render_metric_cards, render_threshold_band
from ui.data import load_model_summary


def _render_header(best_name: str) -> None:
    model_label = best_name.replace("_", " ").title()
    st.sidebar.markdown(
        f"""
        <div class="sb-brand">
            <div class="sb-brand-icon">🛡️</div>
            <div>
                <div class="sb-brand-title">Intrusion Triage</div>
                <div class="sb-brand-sub">UNSW-NB15 · SOC</div>
            </div>
        </div>
        <div class="sb-status"><span class="dot"></span> Model loaded · {model_label}</div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar(config: dict) -> TriageThresholds:
    """Render the entire sidebar and return the active thresholds."""
    best_name, best_metrics = load_model_summary(config["paths"]["metrics_file"])

    _render_header(best_name)
    if best_metrics:
        render_metric_cards(best_metrics)
    else:
        st.sidebar.caption(
            "Metrics not found — run the pipeline to populate model scores."
        )

    st.sidebar.divider()
    st.sidebar.markdown(
        '<div class="sb-section-title">Triage Thresholds</div>',
        unsafe_allow_html=True,
    )
    alert_threshold = st.sidebar.slider(
        "Suspicious Alert Threshold",
        min_value=0.10,
        max_value=0.95,
        value=0.50,
        step=0.05,
        help="Flows at or above this probability are flagged as suspicious.",
    )

    high_min = max(0.55, alert_threshold)
    if "high_cutoff" not in st.session_state:
        st.session_state.high_cutoff = 0.80
    st.session_state.high_cutoff = min(
        max(float(st.session_state.high_cutoff), high_min), 1.0
    )
    high_cutoff = st.sidebar.slider(
        "High-Priority Cutoff",
        min_value=high_min,
        max_value=1.0,
        step=0.05,
        key="high_cutoff",
        help="Flows at or above this probability are escalated to HIGH priority.",
    )
    render_threshold_band(alert_threshold, high_cutoff)

    st.sidebar.markdown(
        """
        <div class="sb-footer">
            <div class="sb-section-title">About</div>
            Binary flow triage on the UNSW-NB15 benchmark. Decision-support only —
            a human analyst must verify before any traffic is blocked.
        </div>
        """,
        unsafe_allow_html=True,
    )
    return TriageThresholds(alert_threshold, high_cutoff)
