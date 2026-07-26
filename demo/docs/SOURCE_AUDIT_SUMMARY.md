# Source Audit Summary

## Release decision

The public version was built as an independent clean-room UI shell rather than by deleting selected functions from a production package. This reduces the risk of exposing setup formulas, model metadata, thresholds, data schemas, operational paths or execution behavior.

## Publicly represented surfaces

The demo represents the visible research workflow at a high level:

1. Dashboard
2. ML & Forecast
3. Hybrid Charts (Legacy)
4. Backtest
5. Strong Setups
6. Signal Settings
7. Final Debug
8. Hybrid (Setups + ML)

## High-risk surfaces excluded

- proprietary setup matching and ranking
- feature engineering and preprocessing
- classifier/regressor loading and inference
- regime and higher-timeframe gate formulas
- hybrid score and approval logic
- model metadata, scalers and encoders
- CSV input/output contracts
- file monitoring and external process orchestration
- broker, terminal or MetaTrader integrations
- private configuration, credentials and machine paths
- real research or performance results

## Implementation boundary

The public shell has:

- no private source-module imports
- no model/data/config loading
- no network, subprocess or filesystem-publishing behavior
- no signal or order export
- deterministic in-memory values only

## Validation limits

The package was checked for Python compilation, Tkinter instantiation, UI inventory and a static security scan. These checks do not certify any private production implementation, model, dataset or execution environment.
