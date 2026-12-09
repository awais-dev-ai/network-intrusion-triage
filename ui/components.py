"""Reusable presentational components for the triage dashboard."""

import streamlit as st

from ui.common import PRIORITY_CLASS

_GAUGE_ARC = 251.33  # pi * 80, length of the semicircular gauge path
_GAUGE_COLORS = {"high": "#ef4444", "medium": "#f59e0b", "low": "#10b981"}


def render_hero(
    best_name: str,
    metrics: dict,
    alert_threshold: float,
    high_cutoff: float,
) -> None:
    """Render the branded hero banner with live model/threshold chips."""
    model_label = best_name.replace("_", " ").title()
    recall = metrics.get("recall", 0.0)
    st.markdown(
        f"""
        <div class="hero-banner">
            <div class="hero-top">
                <div>
                    <div class="hero-badge">UNSW-NB15 • SOC DECISION SUPPORT</div>
                    <h1>🛡️ Network Intrusion Triage Dashboard</h1>
                    <p>Prioritizes suspicious network flows for analyst review. Human verification is required before any traffic-blocking action.</p>
                </div>
                <div class="hero-status">
                    <div class="hero-chip"><span class="k">Model</span><span class="v">{model_label}</span></div>
                    <div class="hero-chip"><span class="k">Recall</span><span class="v">{recall:.2%}</span></div>
                    <div class="hero-chip"><span class="k">Alert ≥</span><span class="v">{alert_threshold:.2f}</span></div>
                    <div class="hero-chip"><span class="k">High ≥</span><span class="v">{high_cutoff:.2f}</span></div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_footer() -> None:
    """Render the persistent decision-support disclaimer."""
    st.markdown(
        '<div class="app-footer">⚠️ Decision-support prototype on UNSW-NB15 benchmark data · '
        "Human verification required before any traffic-blocking action.</div>",
        unsafe_allow_html=True,
    )


def render_metric_cards(metrics: dict) -> None:
    """Render the sidebar performance metric cards."""
    recall = metrics.get("recall", 0.0)
    f1 = metrics.get("f1_score", 0.0)
    accuracy = metrics.get("accuracy", 0.0)
    roc_auc = metrics.get("roc_auc", 0.0)
    st.sidebar.markdown(
        f"""
        <div class="sb-section-title">Performance</div>
        <div class="sb-metrics">
            <div class="sb-metric"><span class="lbl">Recall</span><span class="val">{recall:.2%}</span></div>
            <div class="sb-metric"><span class="lbl">F1 Score</span><span class="val">{f1:.2%}</span></div>
            <div class="sb-metric"><span class="lbl">Accuracy</span><span class="val">{accuracy:.2%}</span></div>
            <div class="sb-metric"><span class="lbl">ROC-AUC</span><span class="val">{roc_auc:.4f}</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_threshold_band(alert_threshold: float, high_cutoff: float) -> None:
    """Render the LOW/MEDIUM/HIGH decision band with live cutoff markers."""
    low_width = alert_threshold * 100.0
    med_width = max(0.0, high_cutoff - alert_threshold) * 100.0
    high_width = max(0.0, 1.0 - high_cutoff) * 100.0
    segments = [
        ("low", low_width, "LOW"),
        ("med", med_width, "MED"),
        ("high", high_width, "HIGH"),
    ]
    seg_html = ""
    for css_class, width, text in segments:
        label = text if width >= 14 else ""
        seg_html += (
            f'<div class="seg {css_class}" style="width:{width:.2f}%">{label}</div>'
        )
    st.sidebar.markdown(
        f"""
        <div class="threshold-band">{seg_html}</div>
        <div class="threshold-legend">
            <span>Alert ≥ <b>{alert_threshold:.2f}</b></span>
            <span>High ≥ <b>{high_cutoff:.2f}</b></span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_stat_cards(total: int, high_n: int, med_n: int, low_n: int) -> None:
    """Render the batch summary cards."""
    st.markdown(
        f"""
        <div class="stat-grid">
            <div class="stat-card">
                <div class="ico">📊</div>
                <div><div class="lbl">Total Flows</div><div class="val">{total:,}</div></div>
            </div>
            <div class="stat-card high">
                <div class="ico">🔴</div>
                <div><div class="lbl">High Priority</div><div class="val">{high_n:,}</div></div>
            </div>
            <div class="stat-card medium">
                <div class="ico">🟠</div>
                <div><div class="lbl">Medium Priority</div><div class="val">{med_n:,}</div></div>
            </div>
            <div class="stat-card low">
                <div class="ico">🟢</div>
                <div><div class="lbl">Low Priority</div><div class="val">{low_n:,}</div></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_priority_summary(high_n: int, med_n: int, low_n: int) -> None:
    """Render colored priority chips plus a stacked distribution bar."""
    total = max(high_n + med_n + low_n, 1)
    high_pct = high_n / total * 100.0
    med_pct = med_n / total * 100.0
    low_pct = low_n / total * 100.0
    st.markdown(
        f"""
        <div class="priority-chips">
            <div class="priority-chip high">🔴 HIGH <span class="count">{high_n:,}</span></div>
            <div class="priority-chip medium">🟠 MEDIUM <span class="count">{med_n:,}</span></div>
            <div class="priority-chip low">🟢 LOW <span class="count">{low_n:,}</span></div>
        </div>
        <div class="stack-bar">
            <div class="seg high" style="width:{high_pct:.2f}%"></div>
            <div class="seg medium" style="width:{med_pct:.2f}%"></div>
            <div class="seg low" style="width:{low_pct:.2f}%"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state() -> None:
    """Render the placeholder shown before any flows are loaded."""
    st.markdown(
        """
        <div class="empty-state">
            <div class="ico">📥</div>
            <div class="title">No flows loaded yet</div>
            <div class="txt">Upload a UNSW-NB15 Parquet file or load 200 sample test flows to begin triage.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_result_card(
    prob: float,
    pred: int,
    priority: str,
    baseline_label: str,
    alert_threshold: float,
    high_cutoff: float,
) -> None:
    """Render a single-flow verdict card with an animated semicircular gauge."""
    css_class = PRIORITY_CLASS[priority]
    color = _GAUGE_COLORS[css_class]
    offset = _GAUGE_ARC * (1.0 - max(0.0, min(1.0, prob)))
    if pred == 1:
        verdict_icon, verdict = "⚠️", "Suspicious flow"
    else:
        verdict_icon, verdict = "✅", "Normal flow"

    st.markdown(
        f"""
        <div class="result-card {css_class}">
            <div class="result-main">
                <div class="result-verdict">{verdict_icon} {verdict}</div>
                <div class="result-badge {css_class}">{priority} PRIORITY</div>
                <div class="result-note">
                    Baseline: <b>{baseline_label}</b> · Alert ≥ {alert_threshold:.2f} · High ≥ {high_cutoff:.2f}
                </div>
            </div>
            <div class="gauge-wrap">
                <svg viewBox="0 0 200 120" class="gauge-svg" aria-hidden="true">
                    <path d="M20,100 A80,80 0 0 1 180,100" fill="none"
                          stroke="#e2e8f0" stroke-width="14" stroke-linecap="round" />
                    <path d="M20,100 A80,80 0 0 1 180,100" fill="none"
                          stroke="{color}" stroke-width="14" stroke-linecap="round"
                          class="gauge-fill"
                          stroke-dasharray="{_GAUGE_ARC:.2f}"
                          stroke-dashoffset="{offset:.2f}" />
                </svg>
                <div class="gauge-value">{prob:.1%}</div>
                <div class="gauge-caption">suspicious risk</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_how_it_works() -> None:
    """Render a compact explanation of the scoring pipeline."""
    with st.expander("ℹ️ How scoring works"):
        st.markdown(
            """
            - **Unlisted features** are filled from the selected baseline — the median of
              normal or attack flows from the training split.
            - The active model outputs a **suspicious probability** for each flow.
            - Probability ≥ **alert threshold** → flagged as suspicious.
            - Probability ≥ **high-priority cutoff** → escalated to **HIGH** priority.
            - This is decision support only; a human must verify before blocking traffic.
            """
        )
