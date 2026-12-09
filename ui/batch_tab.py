"""Batch flow upload, scoring, filtering, and export."""

import pandas as pd
import streamlit as st

from src.preprocessing import prepare_features
from ui.common import PRIORITY_LABEL, TriageThresholds, triage_priority
from ui.components import (
    render_empty_state,
    render_priority_summary,
    render_stat_cards,
)
from ui.data import load_demo_sample

_DISPLAY_COLUMNS = [
    "proto",
    "service",
    "state",
    "dur",
    "sbytes",
    "dbytes",
    "rate",
    "predicted_label",
    "suspicious_prob",
    "triage_priority",
]


def _build_results_table(filtered: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    display = filtered.head(100).copy()
    display["triage_priority"] = display["triage_priority"].map(PRIORITY_LABEL)
    display_cols = [col for col in _DISPLAY_COLUMNS if col in display.columns]

    column_config: dict = {}
    if "predicted_label" in display_cols:
        column_config["predicted_label"] = st.column_config.NumberColumn(
            "Predicted", format="%d"
        )
    if "suspicious_prob" in display_cols:
        column_config["suspicious_prob"] = st.column_config.ProgressColumn(
            "Risk Score", min_value=0.0, max_value=1.0, format="%.4f"
        )
    if "triage_priority" in display_cols:
        column_config["triage_priority"] = st.column_config.TextColumn("Priority")
    if "dur" in display_cols:
        column_config["dur"] = st.column_config.NumberColumn(
            "Duration", format="%.4f"
        )
    if "rate" in display_cols:
        column_config["rate"] = st.column_config.NumberColumn("Rate", format="%.2f")

    return display[display_cols], column_config


def render_batch_tab(
    config: dict, model, thresholds: TriageThresholds
) -> None:
    """Render the batch triage tab."""
    with st.container(border=True):
        col_up, col_demo = st.columns([3, 1], vertical_alignment="bottom")
        uploaded = col_up.file_uploader(
            "Upload a UNSW-NB15 Parquet file for batch triage",
            type=["parquet"],
            help="The file must contain the configured categorical and numeric feature columns.",
        )
        use_demo = col_demo.button(
            "Load 200 Sample Test Flows",
            type="primary",
            width="stretch",
        )

    if use_demo:
        st.session_state["batch_df"] = load_demo_sample(
            config["paths"]["raw_test"],
            n_rows=200,
            seed=int(config["project"]["seed"]),
        )
    elif uploaded is not None:
        st.session_state["batch_df"] = pd.read_parquet(uploaded)

    df = st.session_state.get("batch_df")
    if df is None:
        render_empty_state()
        return

    try:
        X, _ = prepare_features(df, config, require_target=False)
    except ValueError as exc:
        st.error(f"Schema validation error: {exc}")
        st.stop()

    probs = model.predict_proba(X)[:, 1]
    preds = (probs >= thresholds.alert).astype(int)

    out = df.copy()
    out["predicted_label"] = preds
    out["suspicious_prob"] = probs.round(4)
    out["triage_priority"] = [
        triage_priority(float(p), thresholds.high, thresholds.alert) for p in probs
    ]

    high_n = int((out["triage_priority"] == "HIGH").sum())
    med_n = int((out["triage_priority"] == "MEDIUM").sum())
    low_n = int((out["triage_priority"] == "LOW").sum())

    render_stat_cards(len(out), high_n, med_n, low_n)

    with st.container(border=True):
        st.subheader("Priority Distribution")
        render_priority_summary(high_n, med_n, low_n)

    with st.container(border=True):
        priority_filter = st.multiselect(
            "Filter by Triage Priority",
            options=["HIGH", "MEDIUM", "LOW"],
            default=["HIGH", "MEDIUM", "LOW"],
        )
        filtered = out[out["triage_priority"].isin(priority_filter)].sort_values(
            "suspicious_prob", ascending=False
        )

        display, column_config = _build_results_table(filtered)
        st.dataframe(
            display,
            width="stretch",
            hide_index=True,
            column_config=column_config,
        )
        st.caption(
            f"Showing {min(len(filtered), 100):,} of {len(filtered):,} matching flows. "
            "The CSV download contains all columns."
        )
        st.download_button(
            label="⬇️ Download Triaged Flows (CSV)",
            data=filtered.to_csv(index=False).encode("utf-8"),
            file_name="triaged_flows.csv",
            mime="text/csv",
        )
