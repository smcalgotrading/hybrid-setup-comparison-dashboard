# Public Demo Validation Report

## Tests performed

### Compilation

```bash
python -m py_compile app.py security_check.py
```

Result: **PASS**

### UI smoke test

```bash
python app.py --smoke-test
```

Checks include:

- Tkinter application instantiation
- exact eight-tab inventory and order
- eight dashboard rows
- eight Strong Setup rows
- eight Final Debug rows
- clean application shutdown

Result: **PASS**

### Public-release security guard

```bash
python security_check.py
```

Checks include:

- no model artifacts
- no environment, CSV or log runtime artifacts
- no private-source imports in executable Python
- no network or subprocess imports
- no obvious secret assignments
- no private-key markers
- no absolute Windows user paths

Result: **PASS**

## Not tested

- production models or datasets
- real market data
- broker or terminal connectivity
- live signal export
- native rendering on every operating system

No production functionality was tested because the public shell contains no production functionality.
