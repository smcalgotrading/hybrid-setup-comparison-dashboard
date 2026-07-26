# Hybrid Setup Comparison Dashboard — Public Demo

![Public demo screenshot](screenshots/public-demo.png)

A **portfolio-safe, standalone desktop demonstration** of the visible comparison workflow used by the Hybrid Setup Comparison Dashboard.

The demo presents synthetic rule-based setup scores, ML classification/regression outputs, gating states, hybrid fusion views, debug tables and an illustrative backtest surface. It deliberately excludes proprietary formulas, trained models, private datasets, production configuration and execution integrations.

> **Important:** This is a clean-room UI demonstration. It does not consume market data, perform real inference, export signals or place trades.

## What the demo shows

- Eight synthetic symbol/setup comparison lanes
- Synthetic classification, regression and higher-timeframe gate states
- Dashboard, ML & Forecast, Hybrid Charts, Backtest, Strong Setups, Signal Settings, Final Debug and Hybrid tabs
- Local-only controls for threshold and weighting presentation
- Deterministic synthetic charts, tables and status transitions
- Visible examples of research, comparison and audit workflows

## What is not included

- Proprietary setup definitions or matching formulas
- Feature engineering, preprocessing or expected feature lists
- Trained models, model loading or inference
- Private thresholds, weights, gates or decision formulas
- CSV feeds, signal export or filesystem monitoring
- Broker, MetaTrader, EA, network or execution integration
- Production configuration, credentials or machine paths

See [`docs/PUBLIC_RELEASE_BOUNDARY.md`](docs/PUBLIC_RELEASE_BOUNDARY.md) for the detailed boundary.

## Run

Python 3.10+ is recommended. The demo uses only the Python standard library.

```bash
python app.py
```

Windows:

```bat
run_demo.bat
```

Linux/macOS:

```bash
chmod +x run_demo.sh
./run_demo.sh
```

## Validate

```bash
python -m py_compile app.py security_check.py
python app.py --smoke-test
python security_check.py
```

## Safe integration with the existing repository

This package is intended to be published inside the existing repository under a dedicated `demo/` directory. Do **not** replace the repository's root `README.md`, `LICENSE`, `requirements.txt`, `docs/` or existing screenshots.

Recommended repository layout:

```text
hybrid-setup-comparison-dashboard/
├── README.md                 # existing project README
├── LICENSE                   # existing repository license
├── requirements.txt          # existing project requirements
├── docs/                     # existing documentation
├── images/                   # existing screenshots + demo preview
└── demo/
    ├── app.py
    ├── README.md
    ├── requirements.txt
    ├── run_demo.bat
    ├── run_demo.sh
    ├── security_check.py
    ├── docs/
    └── screenshots/public-demo.png
```

## فارسی

این بسته نسخه نمایشی مستقل و امن پروژه **Hybrid Setup Comparison Dashboard** است. تمام داده‌ها و خروجی‌ها ساختگی هستند و هیچ مدل، دیتاست خصوصی، فرمول تصمیم‌گیری، اتصال متاتریدر یا قابلیت اجرای معامله در آن وجود ندارد.

## Documentation

- [Source audit summary](docs/SOURCE_AUDIT_SUMMARY.md)
- [Public/private release boundary](docs/PUBLIC_RELEASE_BOUNDARY.md)
- [Public architecture](docs/ARCHITECTURE_PUBLIC.md)
- [Security checklist](docs/SECURITY_CHECKLIST.md)
- [GitHub integration guide](docs/GITHUB_INTEGRATION.md)
- [Validation report](docs/VALIDATION_REPORT.md)

## License

The demo is distributed under the license and repository terms of the parent `hybrid-setup-comparison-dashboard` repository. No separate MIT license is asserted by this demo package.
