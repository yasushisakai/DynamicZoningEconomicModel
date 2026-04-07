from __future__ import annotations

import csv
import json
from pathlib import Path

from .types import ScenarioResult


def write_results_summary(results: list[ScenarioResult], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    for result in results:
        rows.append(
            {
                "scenario": result.scenario.name,
                "mechanism": result.mechanism,
                "mechanism_label": result.mechanism_label,
                "schedule_kind": result.scenario.schedule.kind,
                "space": round(result.household.space, 6),
                "density": round(result.household.density, 6),
                "public_goods": round(result.household.public_goods, 6),
                "utility": round(result.household.utility, 6),
                "price": round(result.market.price, 6),
                "quantity": round(result.market.quantity, 6),
                "unconstrained_quantity": round(result.market.unconstrained_quantity, 6),
                "cap": round(result.market.effective_supply.cap, 6),
                "cap_gap": round(
                    result.market.unconstrained_quantity - result.market.effective_supply.cap, 6
                ),
                "cap_binds": result.market.cap_binds,
                "supply_intercept": round(result.market.effective_supply.intercept, 6),
                "supply_slope": round(result.market.effective_supply.slope, 6),
            }
        )

    with (output_dir / "scenario_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(rows, handle, indent=2)

    with (output_dir / "scenario_summary.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
