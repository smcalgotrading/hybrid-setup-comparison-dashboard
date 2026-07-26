# Security Checklist Before Publishing

## Required checks

- [ ] Publish the corrected Hybrid Setup Comparison demo only.
- [ ] Place the package under the repository's `demo/` directory.
- [ ] Do not replace the root `README.md`, `LICENSE`, `requirements.txt` or `docs/`.
- [ ] Confirm no `.env`, private config, dataset, CSV feed or signal export is present.
- [ ] Confirm no `.pkl`, `.joblib`, `.cbm`, `.pt`, `.pth`, `.onnx` or model directory is present.
- [ ] Confirm no broker, terminal, EA or MetaTrader files are present.
- [ ] Confirm screenshots show only synthetic values.
- [ ] Run `python security_check.py`.
- [ ] Run `python -m py_compile app.py security_check.py`.
- [ ] Review every staged file before committing.

## Expected demo files

```text
app.py
security_check.py
README.md
requirements.txt
run_demo.bat
run_demo.sh
.gitignore
docs/
screenshots/public-demo.png
```

## Stop publication if a file contains

- credentials, account identifiers or secrets
- absolute local machine paths
- private feature columns or setup formulas
- model artifacts or metadata
- private thresholds, weights or gate logic
- real performance results
- signal/output contracts or execution endpoints
