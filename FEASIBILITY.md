# Feasibility

Checked 2026-12-02 on a 14-core Apple Silicon laptop (macOS, Darwin 25.6.0).

## Tools
- uv 0.11.31 (Homebrew), which selected CPython 3.13.14 for the environment (system python3 is 3.14.6).
- numpy 2.3.5, pandas 2.3.3, pytest 8.4.2, pinned in `environment/pyproject.toml` and locked in `environment/uv.lock` (sha256 b86a770f83a44ee40927e5e74ef92c197dc2d07840190d4464ef883655991f0d).
- No model calls, no network at run time, no credentials needed.

## Install commands used
```
cd environment && uv lock && uv sync
```

## Pinned inputs
Repository github.com/yutxie/ChatGPT-Behavioral at 69ec5575efc373382de5bfc6e457667c2d0b3e60 (MIT), shallow clone kept in the shared cache, not in the package.

| File | sha256 |
|---|---|
| data/dictator.csv | f9f8d94ce13963646adc5afc192e0e9f5945c893b4527ed0e9c3d5585a9aeeb8 |
| data/ultimatum_strategy.csv | 0e4fbc1b1b210d019c839d4e6a78a4458c3d56ef50f813639ba4b6a9af119b86 |
| plot.ipynb | ec1d7c423d0f8dbc312bf422258f344c6f0d634a025e898492db755ea7deaa1f |

## Preflight
- `pytest -q tests`: 5 passed, 1 skipped before the seal (the skipped test needs the seal).
- Baseline replay on Dictator: 3.8 s for 3 rows of 100,000 draws plus the exact computation.
- Discriminating-power check: 1,000 bootstrap pairs for 2 models finished in under a minute.
- Expected extension cost: 2 roles, 3 rows, 5 bin counts, 2,000 bootstrap pairs per chatbot row; estimated under 5 minutes on CPU (not yet run).
