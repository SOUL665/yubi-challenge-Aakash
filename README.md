# High-Precision Bond Pricing Engine (Problem 1)

Deterministic fixed-income pricing engine supporting `30/360`, `ACT/360`, `ACT/365`, and `ACT/ACT` day-count conventions, cash-flow scheduling, clean/dirty pricing, duration, DV01, and yield price elasticity.

## One-Command Execution
```bash
make run
```
Or via Python:
```bash
pip install -r requirements.txt && pytest -v && python -m src.main
```