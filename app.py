"""Network Intrusion Triage — Streamlit entrypoint.

All presentation lives in the ``ui`` package; this file only wires the pieces
together. Run with: ``streamlit run app.py``.
"""

import streamlit as st

from src.config import load_config, resolve_path
from ui.batch_tab import render_batch_tab
from ui.components import render_footer, render_hero
from ui.data import load_model_summary, load_pipeline
from ui.sidebar import render_sidebar
from ui.single_flow_tab import render_single_flow_tab
from ui.theme import configure_page, inject_styles


def main() -> None:
    """Compose the dashboard from the reusable UI modules."""
    configure_page()
    inject_styles()

    config = load_config()
    model_path = resolve_path(config["paths"]["best_model"])
    best_name, best_metrics = load_model_summary(config["paths"]["metrics_file"])

    if not model_path.exists():
        render_hero(best_name, best_metrics, 0.50, 0.80)
        st.error(
            f"Trained model not found at `{model_path}`. "
            "Run `python -m src.pipeline` first."
        )
        return

    model = load_pipeline(str(model_path))
    thresholds = render_sidebar(config)
    render_hero(best_name, best_metrics, thresholds.alert, thresholds.high)

    tab_batch, tab_single = st.tabs(
        ["📊 Batch Flow Triage", "🔍 Single-Flow Check"]
    )
    with tab_batch:
        render_batch_tab(config, model, thresholds)
    with tab_single:
        render_single_flow_tab(config, model, thresholds)

    render_footer()


if __name__ == "__main__":
    main()
