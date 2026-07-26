# Public Demo Architecture

## Runtime structure

```text
Tkinter Main Thread
├── Hybrid Comparison Dashboard
├── Synthetic Setup/Model State Generator
├── Local Refresh Timer
├── Eight tab views
└── In-memory charts, tables and controls
```

There are no background model services, feed watchers, publishers, broker clients or network connections in this package.

## UI flow

```text
Deterministic Synthetic Generator
             ↓
In-memory setup/model snapshots
             ↓
Rule / ML / gate / hybrid presentation
             ↓
Local status footer
```

## Research concepts represented visually

The shell illustrates a workflow in which rule-based setups, classifier outputs, regression outputs and gating states can be inspected side by side before a final hybrid decision is presented. Only the interface and high-level workflow are represented; no proprietary decision path is reproduced.

## Synthetic data policy

All visible values are generated from deterministic mathematical functions or fixed local random seeds. They are not derived from market prices, private models, datasets, backtest outputs or production configuration.
