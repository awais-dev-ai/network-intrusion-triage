"""Page configuration and global styling for the triage dashboard."""

import streamlit as st

_CSS = """
<style>
:root {
    --brand-900: #0f172a;
    --brand-800: #1e293b;
    --brand-600: #0284c7;
    --brand-500: #0ea5e9;
    --ink: #0f172a;
    --muted: #64748b;
    --line: #e2e8f0;
    --surface: #ffffff;
    --bg: #f8fafc;
    --high: #ef4444;
    --medium: #f59e0b;
    --low: #10b981;
    --radius: 12px;
    --shadow-sm: 0 1px 3px rgba(15, 23, 42, 0.05);
    --shadow-md: 0 8px 22px rgba(15, 23, 42, 0.08);
}

/* ---------- Page shell (extra top padding clears the fixed toolbar) ---------- */
.block-container {
    padding-top: 4rem;
    padding-bottom: 2.5rem;
}

/* ---------- Hero ---------- */
.hero-banner {
    background:
        radial-gradient(1100px 320px at 88% -20%, rgba(14, 165, 233, 0.35), transparent 60%),
        linear-gradient(135deg, #0f172a 0%, #1e293b 60%, #0369a1 100%);
    padding: 1.5rem 2rem;
    border-radius: 16px;
    color: #f8fafc;
    margin-bottom: 1.4rem;
    border: 1px solid rgba(56, 189, 248, 0.25);
    box-shadow: 0 10px 30px rgba(15, 23, 42, 0.18);
}
.hero-top {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 1.4rem;
    flex-wrap: wrap;
}
.hero-banner h1 {
    margin: 0;
    font-size: 1.85rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: #ffffff;
}
.hero-banner p {
    margin: 0.45rem 0 0 0;
    font-size: 0.96rem;
    color: #cbd5e1;
    max-width: 640px;
}
.hero-badge {
    display: inline-block;
    background: rgba(56, 189, 248, 0.18);
    color: #7dd3fc;
    padding: 0.2rem 0.65rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    margin-bottom: 0.55rem;
    border: 1px solid rgba(125, 211, 252, 0.3);
}
.hero-status {
    display: flex;
    gap: 0.5rem;
    flex-wrap: wrap;
    align-self: center;
}
.hero-chip {
    display: flex;
    flex-direction: column;
    gap: 0.1rem;
    min-width: 84px;
    padding: 0.45rem 0.7rem;
    border-radius: 10px;
    background: rgba(255, 255, 255, 0.07);
    border: 1px solid rgba(148, 163, 184, 0.28);
}
.hero-chip .k {
    font-size: 0.6rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #94a3b8;
}
.hero-chip .v {
    font-size: 0.9rem;
    font-weight: 800;
    color: #f8fafc;
}

/* ---------- Sidebar shell ---------- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #ffffff 0%, #eef4fb 100%);
    border-right: 1px solid var(--line);
}
[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    padding-top: 1.1rem;
}
.sb-brand {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    padding: 0.2rem 0 0.85rem 0;
}
.sb-brand-icon {
    font-size: 1.7rem;
    line-height: 1;
    width: 2.5rem;
    height: 2.5rem;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 11px;
    background: linear-gradient(135deg, #0f172a 0%, #0369a1 100%);
    box-shadow: 0 4px 12px rgba(3, 105, 161, 0.25);
}
.sb-brand-title {
    font-size: 1.05rem;
    font-weight: 800;
    color: var(--ink);
    letter-spacing: -0.01em;
    line-height: 1.15;
}
.sb-brand-sub {
    font-size: 0.7rem;
    color: var(--muted);
    font-weight: 600;
    letter-spacing: 0.07em;
    text-transform: uppercase;
}
.sb-status {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    font-size: 0.78rem;
    font-weight: 600;
    color: #0f766e;
    background: #ecfdf5;
    border: 1px solid #a7f3d0;
    border-radius: 999px;
    padding: 0.32rem 0.68rem;
    width: fit-content;
    margin-bottom: 0.9rem;
}
.sb-status .dot {
    width: 0.5rem;
    height: 0.5rem;
    border-radius: 50%;
    background: #10b981;
    box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.15);
}
.sb-section-title {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: var(--muted);
    margin: 0.35rem 0 0.55rem 0;
}
.sb-metrics {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0.5rem;
    margin-bottom: 0.4rem;
}
.sb-metric {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 11px;
    padding: 0.5rem 0.62rem;
    box-shadow: var(--shadow-sm);
}
.sb-metric .lbl {
    display: block;
    font-size: 0.63rem;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: var(--muted);
}
.sb-metric .val {
    display: block;
    font-size: 1.02rem;
    font-weight: 800;
    color: var(--ink);
    margin-top: 0.12rem;
    white-space: nowrap;
}

/* ---------- Decision band ---------- */
.threshold-band {
    display: flex;
    height: 1.55rem;
    border-radius: 8px;
    overflow: hidden;
    border: 1px solid var(--line);
    margin: 0.1rem 0 0.35rem 0;
}
.threshold-band .seg {
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.6rem;
    font-weight: 800;
    letter-spacing: 0.05em;
    color: #ffffff;
    white-space: nowrap;
}
.threshold-band .seg.low { background: var(--low); }
.threshold-band .seg.med { background: var(--medium); }
.threshold-band .seg.high { background: var(--high); }
.threshold-legend {
    display: flex;
    justify-content: space-between;
    font-size: 0.68rem;
    color: var(--muted);
    font-weight: 600;
    margin-bottom: 0.2rem;
}
.threshold-legend b { color: var(--ink); }

.sb-footer {
    margin-top: 1rem;
    padding-top: 0.85rem;
    border-top: 1px solid var(--line);
    font-size: 0.73rem;
    color: var(--muted);
    line-height: 1.55;
}

/* ---------- Stat cards ---------- */
.stat-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.75rem;
    margin: 0.35rem 0 1rem 0;
}
.stat-card {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    background: var(--surface);
    border: 1px solid var(--line);
    border-left: 4px solid var(--brand-500);
    border-radius: var(--radius);
    padding: 0.85rem 0.95rem;
    box-shadow: var(--shadow-sm);
}
.stat-card .ico { font-size: 1.35rem; line-height: 1; }
.stat-card .lbl {
    font-size: 0.71rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: var(--muted);
}
.stat-card .val {
    font-size: 1.45rem;
    font-weight: 800;
    color: var(--ink);
    line-height: 1.1;
}
.stat-card.high { border-left-color: var(--high); }
.stat-card.medium { border-left-color: var(--medium); }
.stat-card.low { border-left-color: var(--low); }

/* ---------- Priority summary ---------- */
.priority-chips {
    display: flex;
    gap: 0.6rem;
    flex-wrap: wrap;
    margin: 0.4rem 0 0.7rem 0;
}
.priority-chip {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    font-size: 0.82rem;
    font-weight: 700;
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 999px;
    padding: 0.35rem 0.8rem;
    color: var(--ink);
}
.priority-chip .count { font-weight: 800; }
.priority-chip.high { border-color: #fecaca; background: #fef2f2; }
.priority-chip.medium { border-color: #fde68a; background: #fffbeb; }
.priority-chip.low { border-color: #bbf7d0; background: #f0fdf4; }
.stack-bar {
    display: flex;
    height: 0.7rem;
    border-radius: 999px;
    overflow: hidden;
    background: #eef2f7;
    margin-top: 0.15rem;
}
.stack-bar .seg { height: 100%; }
.stack-bar .seg.high { background: var(--high); }
.stack-bar .seg.medium { background: var(--medium); }
.stack-bar .seg.low { background: var(--low); }

/* ---------- Empty state ---------- */
.empty-state {
    text-align: center;
    padding: 2.4rem 1rem;
    border: 1.5px dashed #cbd5e1;
    border-radius: 14px;
    background: #fbfdff;
}
.empty-state .ico { font-size: 2rem; }
.empty-state .title {
    font-weight: 800;
    color: var(--ink);
    font-size: 1.02rem;
    margin-top: 0.3rem;
}
.empty-state .txt {
    color: var(--muted);
    font-size: 0.86rem;
    margin-top: 0.25rem;
}

/* ---------- Result card + gauge ---------- */
.result-card {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1.4rem;
    border-radius: 16px;
    padding: 1.25rem 1.5rem;
    border: 1px solid var(--line);
    background: var(--surface);
    margin-top: 0.9rem;
}
.result-card.high { background: #fef2f2; border-color: #fecaca; }
.result-card.medium { background: #fffbeb; border-color: #fde68a; }
.result-card.low { background: #f0fdf4; border-color: #bbf7d0; }
.result-main { flex: 1; min-width: 0; }
.result-verdict { font-size: 1.1rem; font-weight: 800; color: var(--ink); }
.result-badge {
    display: inline-block;
    margin-top: 0.5rem;
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    padding: 0.28rem 0.7rem;
    border-radius: 999px;
    color: #ffffff;
}
.result-badge.high { background: var(--high); }
.result-badge.medium { background: var(--medium); }
.result-badge.low { background: var(--low); }
.result-note {
    margin-top: 0.65rem;
    font-size: 0.8rem;
    color: var(--muted);
}
.result-note b { color: var(--ink); }
.gauge-wrap {
    position: relative;
    width: 190px;
    height: 120px;
    flex-shrink: 0;
}
.gauge-svg { width: 190px; height: 114px; display: block; }
.gauge-fill { transition: stroke-dashoffset 0.8s ease; }
.gauge-value {
    position: absolute;
    left: 0;
    right: 0;
    top: 56px;
    text-align: center;
    font-size: 1.6rem;
    font-weight: 800;
    color: var(--ink);
}
.gauge-caption {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    text-align: center;
    font-size: 0.63rem;
    font-weight: 700;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    color: var(--muted);
}

/* ---------- Tabs, expanders & footer ---------- */
.stTabs [data-baseweb="tab-list"] { gap: 0.5rem; }
.stTabs [data-baseweb="tab"] {
    border-radius: 8px 8px 0 0;
    padding: 0.5rem 1.2rem;
    font-weight: 600;
}
.stTabs [aria-selected="true"] { color: var(--brand-600); }

[data-testid="stExpander"] {
    border-radius: var(--radius);
    border: 1px solid var(--line);
    background: var(--surface);
}

.app-footer {
    margin-top: 1.6rem;
    padding-top: 1rem;
    border-top: 1px solid var(--line);
    color: var(--muted);
    font-size: 0.78rem;
    text-align: center;
}

/* ---------- Motion ---------- */
.stat-card, .sb-metric, .priority-chip {
    transition: transform 0.16s ease, box-shadow 0.16s ease;
}
.stat-card:hover, .sb-metric:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-md);
}

@media (max-width: 900px) {
    .stat-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 700px) {
    .hero-status { width: 100%; }
    .result-card { flex-direction: column; align-items: flex-start; }
    .gauge-wrap { align-self: center; }
}
</style>
"""


def configure_page() -> None:
    """Set the Streamlit page configuration (must run first)."""
    st.set_page_config(
        page_title="Network Intrusion Triage (UNSW-NB15)",
        page_icon="🛡️",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def inject_styles() -> None:
    """Inject the global dashboard stylesheet."""
    st.markdown(_CSS, unsafe_allow_html=True)
