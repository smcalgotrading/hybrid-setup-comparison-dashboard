# Hybrid Setup Comparison Dashboard

[![Status](https://img.shields.io/badge/status-active-blue)](#current-status)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](#technology-stack)
[![License](https://img.shields.io/badge/license-see%20LICENSE-lightgrey)](LICENSE)

A professional desktop research dashboard for evaluating, comparing, and debugging trading setups through a unified **rule-based + machine learning + backtest** workflow. It combines live setup matching, multi-model ML inference, configurable gating, hybrid decision fusion, and structured output export inside a single research environment.

![Dashboard Model Selection](images/01-dashboard-model-selection.png)

---

> This repository focuses on research, comparison, scoring, debugging, and backtest review.  
> It is not the live position-management dashboard and it is not the MetaTrader execution layer.

---

## Table of Contents

- [Overview](#overview)
- [Key Capabilities](#key-capabilities)
- [Research Workflow](#research-workflow)
- [System Components](#system-components)
- [Why a Hybrid Dashboard Matters](#why-a-hybrid-dashboard-matters)
- [Technology Stack](#technology-stack)
- [Installation](#installation)
- [Requirements](#requirements)
- [How to Run](#how-to-run)
- [Configuration](#configuration)
- [Model Folder Convention](#model-folder-convention)
- [CSV Input Format](#csv-input-format)
- [Output Files](#output-files)
- [Screenshots](#screenshots)
- [Project Structure](#project-structure)
- [Potential Use Cases](#potential-use-cases)
- [Design Priorities](#design-priorities)
- [Roadmap](#roadmap)
- [Current Status](#current-status)
- [In Scope](#in-scope)
- [Out of Scope](#out-of-scope)
- [Repository Note](#repository-note)
- [Risk Disclaimer](#risk-disclaimer)
- [Summary](#summary)
- [License](#license)

---

## Overview

**Hybrid Setup Comparison Dashboard** is a strategy research application designed to help quants and systematic traders:

- compare multiple setup definitions under the same evaluation logic
- integrate machine learning forecasts into traditional rule-based signals
- apply configurable thresholds and gates to convert raw outputs into higher-confidence decisions
- inspect the full decision pipeline through live debug views
- evaluate historical behavior through backtest metrics and equity curves

The dashboard is built around a practical research loop: observe live or exported market snapshots, match setups, run model inference, gate the resulting votes, build a hybrid score, review debug states, and export signals for downstream analysis.

---

## Key Capabilities

### 1. Multi-Setup Comparison
Load and benchmark hundreds of predefined trading setups against the same live data stream. Weighted Signal Strength Indicators (SSI) are computed for each match, and a best setup can be selected per iteration using configurable criteria such as maximum SSI, support, reward, or distribution.

### 2. Machine Learning Forecast Integration
Run multiple ML models simultaneously on each incoming market snapshot. The platform supports:

- **classical classifiers/regressors** — CatBoost (`.cbm`, `.pkl`), scikit-learn, **XGBoost**, and **LightGBM**
- **deep time-series models** — PyTorch architectures such as **TSMixer**, **DLinear**, **CNN1D**, **TCN**, **GRU**, **LSTM-attention**, and NeuralForecast-family models (`.pt`, `.pth`)
- **regime/gate models** — dedicated 2-class classifiers used to determine whether the current market environment is favorable for signal issuance

All models can be loaded with training metadata such as:

- expected feature columns
- encoders and scalers
- label mappings
- target definitions
- model type and horizon

This keeps prediction behavior aligned with the original training pipeline and improves reproducibility.

![ML Forecast Classification Regression](images/02-ml-forecast-classification-regression.png)

![ML Forecast Multi Models](images/03-ml-forecast-multi-models.png)

### 3. Configurable Thresholds and Signal Controls
Raw predictions rarely create good signals on their own. The interface exposes tunable parameters for both regular and strong signals, including:

- direction percentage thresholds
- minimum support counts
- distribution and reward cutoffs
- SSI thresholds
- minimum match counts
- boost factor controls
- class probability thresholds
- regression magnitude thresholds

These controls make it possible to study the trade-off between signal frequency and signal quality without changing core logic.

### 4. Regime and Higher-Timeframe Gating
Signals can be filtered using multiple layers of contextual gating:

- **Fusion Gate** — requires the ML margin and rule vote to exceed minimum thresholds and agree on direction; configurable as `BOTH`, `EITHER`, `ML_ONLY`, or `RULE_ONLY`
- **Regime Gate** — uses a dedicated 2-class model, such as `GateRegime2C`, to decide whether the current regime is tradeable; signals are vetoed if `P(TRADE_OK)` falls below a threshold or if outputs become stale
- **ML Ensemble Gate** — a higher-timeframe hard gate that can veto, require agreement, or override ensemble direction when longer-term context is sufficiently strong
- **freshness / TTL control** — prevents outdated model outputs from influencing the current decision cycle

This layered design helps suppress signals that may look valid locally but are inconsistent with the broader market state.

![Signal Settings and Gates](images/05-signal-settings-and-gates.png)

### 5. Hybrid Rule + ML Decision Fusion
The core of the system is a **hybrid scoring engine** that fuses three directional sources into one final decision:

1. **Setup Vote** — derived from matched rule-based setups using support, reward, distribution, and SSI, then normalized to `[-1, +1]`
2. **ML Classification Vote** — aggregated across enabled classifiers using ensemble or smoothing logic, then mapped to `[-1, +1]`
3. **ML Regression Vote** — averaged across enabled regressors and mapped to `[-1, +1]` using selectable transforms such as `tanh`, `atan`, or `softsign`

These votes are combined through:

- user-adjustable weights such as `w_rule`, `w_cls`, and `w_reg`
- confidence weighting
- consensus boost when all sources agree on direction
- dynamic regression weighting under uncertainty
- optional direction override logic under strong higher-timeframe agreement

The resulting hybrid score is then thresholded into `Buy`, `Sell`, or `No Trade`.

![Hybrid Weighted Build Debug](images/06-hybrid-weighted-build-debug.png)

### 6. Debug Visibility and Decision Transparency
The **Final Debug** tab exposes each iteration’s internal state, including:

- raw ML probabilities
- regression outputs
- setup vote
- final fused score
- gate states such as `gate_ok`, `thr_ok`, `issued_ok`, and `approved`
- reasons for signal blocking or approval

This audit-friendly design is useful for:

- understanding why a signal passed or failed
- validating threshold interactions
- checking regime and higher-timeframe filters
- debugging unexpected behavior
- documenting final decision logic

![Final Debug Decision Table](images/07-final-debug-decision-table.png)

### 7. Backtest Review
A built-in backtest module allows evaluation of the current rule-based or hybrid logic over selected historical ranges. Typical outputs include:

- equity curve
- trade count
- win rate
- Sharpe ratio
- maximum drawdown
- threshold-sensitive performance comparisons

This creates a closed research loop from signal construction to measurable outcome review.

![Backtest Equity Curve](images/04-backtest-equity-curve.png)

---

## Research Workflow

A typical research session follows this sequence:

1. Load setup definitions and model folders.
2. Connect the dashboard to a live or exported CSV feed.
3. Match rule-based setups against each new row.
4. Run enabled ML models on the same input.
5. Review classification probabilities and regression outputs.
6. Adjust thresholds, confidence levels, and gate logic.
7. Build the final hybrid score.
8. Inspect the debug table to understand decision outcomes.
9. Run or review backtest results.
10. Export approved signals for downstream analysis.

---

## System Components

### A. Signal Definition Layer
Contains rule-based setups, match logic, support statistics, distribution data, reward metrics, and weighted signal definitions.

### B. Forecast Layer
Contains ML inference workflows for classification, regression, and deep time-series predictions using both classical and neural models.

### C. Decision Fusion Layer
Combines rule and model outputs through thresholds, weights, confidence scaling, regime filters, higher-timeframe gates, and agreement logic.

### D. Evaluation Layer
Provides live debug inspection, output writers, and historical backtest analysis.

---

## Why a Hybrid Dashboard Matters

Research pipelines often become fragmented across notebooks, scripts, model artifacts, and separate backtest tools. That fragmentation makes it difficult to answer critical questions:

- Did the ML forecast improve the base setup or just add noise?
- Which threshold blocked the signal?
- Was the signal rejected by regime logic, higher-timeframe logic, or fusion logic?
- Which component contributed most to the final score?
- Did the hybrid approach reduce noise without removing opportunity?

A unified dashboard shortens this loop. It lets the researcher view rule logic, model inference, gating, and performance analysis in one place, improving both speed and auditability.

---

## Technology Stack

- **Python 3.10+**
- **Desktop UI** — `tkinter`, `ttkbootstrap`
- **Data handling** — `pandas`, `numpy`
- **Classical ML** — `scikit-learn`, `CatBoost`, `XGBoost`, `LightGBM`
- **Deep learning** — `PyTorch`
- **Charts** — `matplotlib`, `seaborn`
- **File monitoring** — `watchdog`
- **Optimization / search helpers** — `SciPy`, `DEAP`
- **Utilities** — `joblib`, `json`

---

## Installation

This repository may require private assets such as proprietary setup definitions, trained models, and internal configuration files that are not included in the public version.

If all required local assets are available, a typical setup process is:
```bash
git clone https://github.com/smcalgotrading/hybrid-setup-comparison-dashboard.git
cd hybrid-setup-comparison-dashboard

python -m venv .venv
source .venv/bin/activate
```

On Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Requirements

A representative environment may include:

- Python `3.10+`
- `pip`
- a local folder for setup definitions
- a local folder for trained ML models
- a CSV input source containing the expected feature columns

Example `requirements.txt`:

```txt
pandas
numpy
matplotlib
seaborn
scikit-learn
catboost
xgboost
lightgbm
torch
joblib
watchdog
ttkbootstrap
scipy
deap
```

Adjust versions based on your actual implementation.

---

## How to Run

Running the application may require private configuration files, setup definitions, model artifacts, and input sources that are not included in the public repository.
If your local environment contains the required assets, a typical launch command may be:

```bash
python src/main.py
```

If it is packaged differently, replace the command with the correct launcher, for example:

```bash
python app.py
```

Typical startup process:

1. Launch the desktop app.
2. Load setup definitions.
3. Load model directories.
4. Point the dashboard to the CSV feed.
5. Configure thresholds and gates.
6. Start monitoring and review outputs in real time.

---

## Configuration

Common configuration areas include:

### Setup Configuration
- setup CSV path
- matching logic parameters
- weighting rules
- support and distribution filters

### Model Configuration
- classifier directory
- regressor directory
- regime model path
- enabled/disabled model selection
- ensemble behavior

### Threshold Configuration
- buy/sell score thresholds
- confidence minimums
- support minimums
- strong-signal cutoffs
- probability thresholds
- regression transforms

### Gate Configuration
- fusion gate mode
- regime threshold
- higher-timeframe confirmation mode
- stale prediction tolerance
- agreement requirements

### Output Configuration
- signal export path
- debug export path
- backtest output path
- append versus overwrite behavior

Example config:

```json
{
  "setup_csv": "data/setups.csv",
  "input_csv": "data/live_feed.csv",
  "classifier_dir": "models/classifiers",
  "regressor_dir": "models/regressors",
  "regime_model": "models/gates/regime.pkl",
  "output_dir": "outputs",
  "fusion_mode": "BOTH"
}
```

---

## Model Folder Convention

A practical folder structure for models may look like this:

```text
models/
├─ classifiers/
│  ├─ catboost_model_01.cbm
│  ├─ sklearn_model_02.pkl
│  ├─ xgboost_model_03.json
│  ├─ lightgbm_model_04.txt
│  └─ metadata/
├─ regressors/
│  ├─ reg_model_01.pkl
│  ├─ tsmixer_forecast.pt
│  ├─ dlinear_forecast.pt
│  └─ metadata/
└─ gates/
   ├─ regime_model.pkl
   └─ metadata/
```

Each model should ideally include or reference metadata such as:

- expected feature list
- label mapping
- scaler or encoder artifacts
- training window or timeframe
- model type
- prediction target
- forecast horizon

This prevents feature mismatch and improves reproducibility.

---

## CSV Input Format

The dashboard expects a row-based CSV feed where each new row represents a fresh market snapshot or bar update.

A simplified example:

```csv
timestamp,symbol,open,high,low,close,volume,rsi,ema_fast,ema_slow,atr,feature_1,feature_2
2025-01-10 10:00:00,EURUSD,1.0950,1.0962,1.0944,1.0958,1250,58.2,1.0954,1.0948,0.0011,0.43,-0.18
2025-01-10 10:05:00,EURUSD,1.0958,1.0968,1.0951,1.0963,1420,60.1,1.0959,1.0950,0.0012,0.47,-0.09
```

Typical expectations:

- one row per time step
- stable column names
- no missing mandatory features
- preprocessing consistent with model training
- timestamp ordering preserved

Required columns are typically matched against each model’s metadata at startup, and feature mismatches should be reported before live processing begins.

If your project uses a strict schema, list required columns explicitly.

---

## Output Files

Typical outputs may include:

### 1. Signal Export
Approved signals written to CSV for downstream consumption.

Example:

```csv
timestamp,symbol,setup_name,rule_vote,cls_vote,reg_vote,hybrid_score,decision,approved
2025-01-10 10:05:00,EURUSD,setup_A,0.72,0.61,0.35,0.58,BUY,True
```

### 2. Debug Export
Detailed row-by-row diagnostics for research and auditing.

Possible fields include:

- raw probabilities
- predicted class
- regression output
- setup score
- gate status
- threshold pass/fail flags
- final decision state

### 3. Backtest Results
Historical summaries such as:

- trade count
- win rate
- average return
- Sharpe ratio
- max drawdown
- equity curve series

---

## Screenshots

| Dashboard & Model Selection | ML Forecast (Class/Reg) |
|---|---|
| ![Dashboard](images/01-dashboard-model-selection.png) | ![Forecast](images/02-ml-forecast-classification-regression.png) |

| Multi-Model Comparison | Backtest Equity Curve |
|---|---|
| ![Multi Models](images/03-ml-forecast-multi-models.png) | ![Backtest](images/04-backtest-equity-curve.png) |

| Signal Settings & Gates | Hybrid Build Debug |
|---|---|
| ![Settings](images/05-signal-settings-and-gates.png) | ![Hybrid](images/06-hybrid-weighted-build-debug.png) |

| Final Debug Table |
|---|
| ![Debug](images/07-final-debug-decision-table.png) |

---

## Project Structure

```text
hybrid-setup-comparison-dashboard/
├─ images/
│  ├─ 01-dashboard-model-selection.png
│  ├─ 02-ml-forecast-classification-regression.png
│  ├─ 03-ml-forecast-multi-models.png
│  ├─ 04-backtest-equity-curve.png
│  ├─ 05-signal-settings-and-gates.png
│  ├─ 06-hybrid-weighted-build-debug.png
│  └─ 07-final-debug-decision-table.png
├─ src/
├─ docs/
├─ models/
├─ data/
├─ outputs/
├─ README.md
├─ requirements.txt
└─ LICENSE
```

---

## Potential Use Cases

- comparing multiple strategy variants under identical conditions
- ML-assisted trade filtering
- confidence threshold tuning
- regime-aware signal suppression
- higher-timeframe confirmation workflows
- debug-first strategy development
- backtest-driven refinement

---

## Design Priorities

The system is built around a few clear priorities:

- **comparability** — evaluate multiple setups in one environment
- **hybrid intelligence** — combine rule-based logic with ML outputs
- **configurability** — expose thresholds, weights, and gates for research
- **transparency** — inspect intermediate and final decision logic
- **auditability** — preserve enough detail for post-analysis
- **research efficiency** — reduce switching between disconnected tools

---

## Roadmap

Possible next steps for the project:

- richer setup analytics and ranking views
- model performance tracking inside the dashboard
- feature importance or contribution inspection
- batch evaluation across multiple symbols
- improved configuration profiles
- experiment logging and reproducibility reports
- optional packaging for easier local distribution

---

## Current Status

This repository presents a mature research dashboard focused on signal development, validation, and offline evaluation. The visible interface suggests an active workflow built for real-time monitoring and iterative experimentation.

---

## In Scope

- live setup matching and scoring
- multi-model ML inference
- threshold and gate configuration
- hybrid signal fusion
- CSV export
- backtesting and debug review

---

## Out of Scope

- direct broker execution
- portfolio optimization
- risk engine and position sizing
- production trade supervision
- web-based multi-user deployment

---

## Repository Note

This repository is provided for portfolio, review, and evaluation purposes only.

No permission is granted to use, copy, modify, distribute, sublicense, or create derivative works from any part of this repository without prior written permission from the copyright holder.

Some components of the full system, including private models, internal infrastructure, proprietary datasets, and execution-layer integrations, are not included in the public repository.

---


## License

This repository is proprietary and provided for viewing and evaluation purposes only.

See the [LICENSE](LICENSE) file for full terms.


---


## Public Demo

A portfolio-safe, clean-room demonstration of the Hybrid Setup Comparison Dashboard is available in the [`demo/`](demo/) directory.

The demo uses synthetic data and does not include proprietary setup rules, trained models, private datasets, broker connectivity, production backtest logic, credentials, or live trading functionality.

[View public demo documentation](demo/README.md)

![Hybrid Setup Comparison Dashboard Public Demo](images/public-demo.png)


---

## Risk Disclaimer

This repository is provided for research and evaluation purposes only. Nothing here constitutes financial, investment, or trading advice. Past performance does not guarantee future results.

---

## Summary

**Hybrid Setup Comparison Dashboard** is a professional quantitative research tool that unifies setup comparison, ML forecasting, threshold tuning, context-aware gating, hybrid decision fusion, debug inspection, and backtest evaluation in a single desktop workflow.

Its main value is not only in producing signals, but in making the full signal pipeline visible, testable, and explainable.


## Author

Maintained by **Hamid Haddadian**  
GitHub: [@smcalgotrading](https://github.com/smcalgotrading)
