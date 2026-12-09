"""Cached data loading and model access for the Streamlit UI."""

import json
from typing import Any

import joblib
import pandas as pd
import streamlit as st

from src.config import resolve_path


@st.cache_resource
def load_pipeline(model_path: str):
    """Load the serialized scikit-learn pipeline once per session."""
    return joblib.load(model_path)


@st.cache_data
def load_metrics(metrics_path: str) -> dict[str, Any]:
    """Load the metrics JSON written by the training pipeline."""
    with open(metrics_path, "r", encoding="utf-8") as handle:
        return json.load(handle)


@st.cache_data
def load_model_summary(metrics_path: str) -> tuple[str, dict[str, Any]]:
    """Return the selected model name and its metrics (empty dict if missing)."""
    path = resolve_path(metrics_path)
    if not path.exists():
        return "random_forest", {}
    payload = load_metrics(str(path))
    best_name = payload.get("best_model", "random_forest")
    return best_name, payload.get("models", {}).get(best_name, {})


@st.cache_data
def load_demo_sample(test_path: str, n_rows: int = 200, seed: int = 42) -> pd.DataFrame:
    """Return a deterministic sample of raw test flows for the demo button."""
    df = pd.read_parquet(resolve_path(test_path))
    return df.sample(n=min(n_rows, len(df)), random_state=seed).reset_index(drop=True)


@st.cache_data
def load_baselines(
    train_path: str, num_cols: tuple[str, ...]
) -> dict[str, dict[str, float]]:
    """Compute median feature baselines for normal and attack training flows."""
    path = resolve_path(train_path)
    zeros = {col: 0.0 for col in num_cols}
    if not path.exists():
        return {"normal": dict(zeros), "attack": dict(zeros)}

    df = pd.read_parquet(path, columns=list(num_cols) + ["label"])
    baselines: dict[str, dict[str, float]] = {}
    for key, mask in (("normal", df["label"] == 0), ("attack", df["label"] == 1)):
        medians = df.loc[mask, list(num_cols)].median()
        baselines[key] = {col: float(medians.get(col, 0.0)) for col in num_cols}
    return baselines
