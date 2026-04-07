# Dynamic Zoning Economic Model

This repository contains a parameterized toy model for researching dynamic zoning as a tradeoff between private space consumption and public-goods provision.

## What the model does

- Solves a household choice problem over `space` and `public_goods`
- Represents dynamic zoning as a policy feasibility frontier
- Maps the chosen bundle into a constrained housing market
- Compares baseline, moderate, and aggressive zoning scenarios
- Produces reproducible static SVG figures and summary outputs

## Quick start

Run the model and generate figures:

```powershell
python -m dynamic_zoning
```

Run the tests:

```powershell
python -m unittest discover -s tests
```

Generated outputs are written to `outputs/`.
