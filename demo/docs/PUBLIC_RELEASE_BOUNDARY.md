# Public Release Boundary

## Included

| Surface | Public implementation |
|---|---|
| Desktop dashboard | Standalone Tkinter shell |
| Eight research tabs | Preserved as clean-room views |
| Multi-symbol comparison | Deterministic synthetic rows |
| Rule, classifier and regressor views | Synthetic values only |
| Gate and approval states | Illustrative flags and reasons |
| Hybrid charts | Locally generated mathematical curves |
| Backtest panel | Non-financial illustrative geometry |
| Settings | Local UI state only; no persistence |
| Debug table | Synthetic rows only |

## Excluded

| Private surface | Reason |
|---|---|
| Setup definitions and matching logic | Proprietary research logic |
| Features and preprocessing | Model IP and schema leakage risk |
| Models and inference code | Proprietary artifacts and behavior |
| Threshold/gate/fusion formulas | Core decision IP |
| Private configurations | Operational fingerprinting |
| CSV feeds and output contracts | Data and downstream integration risk |
| Broker/terminal/MetaTrader bridges | Execution risk |
| Real backtest and performance data | Confidential research results |
| Credentials and machine paths | Security risk |

## Hard guarantees in `app.py`

The public application:

- uses only Python standard-library modules
- does not import a private package
- does not open sockets or make HTTP calls
- does not launch subprocesses
- does not read models, datasets, profiles or environment files
- does not write signals, orders or terminal files
- does not persist user-entered settings
- cannot enable live execution

## Repository policy

Publish this package under `demo/` in the existing public repository. Keep the root README, license, requirements and project documentation intact. Do not mix the public demo with private source, model artifacts, datasets or runtime outputs.
