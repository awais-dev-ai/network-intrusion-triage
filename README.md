# Network Intrusion Triage (UNSW-NB15)

[![CI](https://github.com/awais-dev-ai/network-intrusion-triage/actions/workflows/ci.yml/badge.svg)](https://github.com/awais-dev-ai/network-intrusion-triage/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.9.1-F7931E?style=flat-square&logo=scikit-learn&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.67.0-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![License](https://img.shields.io/github/license/awais-dev-ai/network-intrusion-triage?style=flat-square)
![Dataset](https://img.shields.io/badge/Dataset-UNSW--NB15-0A66C2?style=flat-square)

A modular, reproducible machine-learning pipeline and interactive triage interface that classifies network flows as **Normal (`0`)** or **Suspicious (`1`)** to support Security Operations Center (SOC) alert prioritization.

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://network-intrusion-triage.streamlit.app/)
[![Source Code](https://img.shields.io/badge/Source-GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/awais-dev-ai/network-intrusion-triage)
[![Dataset](https://img.shields.io/badge/Dataset-UNSW--NB15-0A66C2?style=for-the-badge)](https://research.unsw.edu.au/projects/unsw-nb15-dataset)

---

## Screenshots

| Batch Flow Triage | Single-Flow Risk Assessment |
|:---:|:---:|
| ![Batch triage](assets/screenshots/ui_batch_triage.png) | ![Single-flow suspicious](assets/screenshots/ui_single_flow_suspicious.png) |

| Dashboard Overview | Single-Flow — Normal Traffic |
|:---:|:---:|
| ![Overview](assets/screenshots/ui_overview.png) | ![Single-flow normal](assets/screenshots/ui_single_flow_normal.png) |

---

## Key Features

- **Two triage modes** — score a Parquet batch of flows (with 200 sample test flows bundled for a one-click demo), or inspect a single flow interactively.
- **Risk-tiered output** — every flow gets a probability plus a `HIGH` / `MEDIUM` / `LOW` priority driven by adjustable SOC thresholds.
- **Leakage-free by construction** — `attack_cat` is dropped before transformation; all imputers, scalers, and encoders are fitted inside a `scikit-learn` `Pipeline` on the training split only.
- **Reproducible artifacts** — one configuration file, one artifact producer, one command to regenerate figures, metrics, and the deployed model.
- **Tested and continuously checked** — `pytest` suite plus GitHub Actions CI on every push.

---

## Architecture Overview

```text
configs/config.yaml (SSOT)
   |
   +--> src/data_loader.py --> src/eda.py --> reports/figures/*.png
   |
   +--> src/preprocessing.py (ColumnTransformer)
           |
           v
        src/models.py (LogReg | RandomForest | HistGradientBoosting)
           |
           v
        src/evaluate.py --> src/pipeline.py (Authoritative Producer)
                               |--> reports/metrics.json
                               |--> data/processed/*.parquet
                               +--> models/best_model.joblib --> app.py (Streamlit UI)
```

### Core Engineering Principles
- **Single Source of Truth:** All file paths, random seeds (`42`), sampling controls, feature schemas, and model hyperparameters are centralized in [`configs/config.yaml`](configs/config.yaml).
- **Single Artifact Producer:** [`src/pipeline.py`](src/pipeline.py) is the sole module responsible for training, evaluating, and persisting `models/best_model.joblib`, `reports/metrics.json`, processed splits, and figures.
- **Leakage-Free Preprocessing:** Target-leaking metadata (`attack_cat`) is excluded prior to transformation; imputation, scaling, and one-hot encoding (`handle_unknown="ignore"`) are fitted strictly on the training split inside `scikit-learn` `Pipeline` objects.

---

## Benchmark Results (Full UNSW-NB15 Test Split — 82,332 Flows)

| Model | Role | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `LogisticRegression` | Linear Baseline | 0.7969 | 0.7417 | 0.9682 | 0.8400 | 0.9110 |
| `RandomForestClassifier` | **Selected (Max Recall)** | 0.8450 | 0.7876 | **0.9837** | 0.8748 | 0.9789 |
| `HistGradientBoostingClassifier` | Balanced Boosting | **0.9068** | **0.8941** | 0.9423 | **0.9176** | **0.9803** |

> **Operational Trade-Off:** `RandomForestClassifier` minimizes missed intrusions (**98.37% Recall**, 738 false negatives), whereas `HistGradientBoostingClassifier` cuts false-positive alerts by **58%** (5,059 vs. 12,023) while maintaining **94.23% Recall** and **0.9176 F1-Score**.

---

## Repository Structure

```text
network-intrusion-triage/
├── .github/
│   ├── workflows/
│   │   ├── ci.yml              # Ruff static checks + pytest on every push / PR
│   │   └── codeql.yml          # CodeQL security scanning
│   └── dependabot.yml          # Automated dependency updates
├── assets/
│   └── screenshots/            # Streamlit UI screenshots used in this README
├── configs/config.yaml         # Centralized configuration (paths, seed, schema, hyperparameters)
├── data/
│   ├── raw/                    # UNSW-NB15 train & test Parquet files (read-only)
│   └── processed/              # Prepared splits generated by src/pipeline.py
├── models/
│   └── best_model.joblib       # Serialized best scikit-learn pipeline
├── notebooks/
│   └── workflow.ipynb          # Interactive exploration & pipeline walkthrough
├── reports/
│   ├── figures/                # EDA, confusion matrix, ROC, and model comparison charts
│   ├── metrics.json            # Structured experiment metrics
│   └── dataset_audit.md        # Schema dictionary, data quality & bias audit
├── src/
│   ├── config.py               # YAML config loader & path resolver
│   ├── data_loader.py          # Parquet ingestion, schema checks & stratified sampling
│   ├── preprocessing.py        # Feature extraction & ColumnTransformer builder
│   ├── eda.py                  # Automated Matplotlib EDA figure generator
│   ├── models.py               # Model factory (LogReg, RandomForest, HistGradientBoosting)
│   ├── evaluate.py             # Metric computation, JSON writer & evaluation plots
│   └── pipeline.py             # End-to-end training & artifact persistence CLI
├── tests/
│   ├── test_data_loader.py     # Schema validation & sampling unit tests
│   └── test_pipeline.py        # Leakage & edge-case resilience tests
├── ui/                         # Modular Streamlit presentation layer
│   ├── theme.py                # Page config, CSS & design tokens
│   ├── common.py               # Shared types & priority helpers
│   ├── data.py                 # Cached model/data/baseline loaders
│   ├── components.py           # Hero, cards, gauge & priority visuals
│   ├── sidebar.py              # Model metrics & triage threshold controls
│   ├── batch_tab.py            # Batch flow triage tab
│   └── single_flow_tab.py      # Single-flow scoring tab
├── app.py                      # Thin Streamlit entrypoint
├── LICENSE                     # MIT
├── requirements.txt            # Pinned direct dependencies
└── requirements.lock.txt       # Full environment lockfile
```

---

## Quickstart

### 0. Try the Hosted Demo
No setup required: **<https://network-intrusion-triage.streamlit.app/>**

### 1. Environment Setup
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.lock.txt
```

### 2. Run the End-to-End Pipeline
Generates EDA figures, processed splits, `reports/metrics.json`, and `models/best_model.joblib`:
```powershell
.\.venv\Scripts\python.exe -m src.pipeline
```
*Tip: For fast local prototyping, set `max_train_rows` and `max_test_rows` in [`configs/config.yaml`](configs/config.yaml) (e.g., `20000` / `10000`); set both to `null` for the full dataset.*

### 3. Run Automated Tests
```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

### 4. Launch the SOC Triage UI
```powershell
.\.venv\Scripts\streamlit.exe run app.py
```
Supports batch `.parquet` flow scoring with triage priority tiers (`HIGH`, `MEDIUM`, `LOW`) and single-flow interactive inspection.

---

## Testing & CI

| Test | What it verifies |
| --- | --- |
| `test_load_parquet_missing_file_raises` | Missing Parquet paths fail loudly with `FileNotFoundError` |
| `test_validate_schema_*` | Empty DataFrames and missing schema columns are rejected |
| `test_sample_stratified_preserves_size_and_classes` | Stratified sampling keeps exact size and class ratios |
| `test_prepare_features_drops_leakage_and_supports_inference` | `attack_cat` / `label` leakage removal and inference mode |
| `test_pipeline_handles_nan_corrupt_and_unseen_categories` | `NaN`, corrupt numerics, and unseen categories survive prediction |

Every push and pull request runs [`.github/workflows/ci.yml`](.github/workflows/ci.yml):

1. Install the exact environment from `requirements.lock.txt`.
2. Ruff static checks (syntax errors, undefined names, unused imports).
3. The full `pytest` suite on Python 3.12.

[`.github/workflows/codeql.yml`](.github/workflows/codeql.yml) adds GitHub CodeQL security scanning on pushes, pull requests, and a weekly schedule. Dependabot keeps `pip` and Actions dependencies current.

---

## Deployment

The app is hosted on **Streamlit Community Cloud** and redeploys automatically on every push to `master`:

| Requirement | Value |
| --- | --- |
| Entry point | `app.py` |
| Dependencies | `requirements.txt` |
| Theme | `.streamlit/config.toml` |
| Runtime artifacts | `models/best_model.joblib`, `reports/metrics.json`, `data/raw/*.parquet` |

No extra deploy workflow is needed — Streamlit Cloud builds from the repository on each commit.

---

## Operational Scope & Limitations

This system is designed as a **decision-support triage tool** to assist analysts in prioritizing suspicious network flows. It is **not** intended for autonomous inline traffic blocking without human-in-the-loop verification and local network baseline calibration.

- **Duplicate rows inflate the metrics.** The UNSW-NB15 splits contain substantial exact-row duplicates (78,519 train / 32,361 test), because repeated short flows share identical aggregated statistics once IP/port identifiers are removed. Reported scores are therefore optimistic relative to genuinely unseen traffic. Full analysis in [`reports/dataset_audit.md`](reports/dataset_audit.md).
- **Recall-first model choice.** The deployed `RandomForestClassifier` was selected for maximum recall (98.37%), which raises false positives. Analysts should expect noisy alerts and tune the in-app thresholds to their environment.
- **No live capture pipeline.** The app scores static Parquet exports; it is not connected to a sensor or packet broker.
- **Benchmark data, not production traffic.** Thresholds are calibrated on UNSW-NB15 medians and must be re-derived for a real network baseline.

---

## Dataset & Citation

This project uses the **UNSW-NB15** dataset, created by the Cyber Range Lab of the Australian Centre for Cyber Security (ACCS), UNSW Canberra, and distributed for academic and non-commercial research use.

- Dataset page: <https://research.unsw.edu.au/projects/unsw-nb15-dataset>
- Moustafa, N., & Slay, J. (2015). *UNSW-NB15: a comprehensive data set for network intrusion detection systems (UNSW-NB15 network data set)*. Military Communications and Information Systems Conference (MilCIS), 1–6.

The dataset is **not** relicensed by this repository; its original terms apply.

---

## License

Released under the [MIT License](LICENSE) — free to use, modify, and distribute with attribution.

> The MIT license covers this repository's source code only. It is a decision-support research prototype, not a certified security product.
