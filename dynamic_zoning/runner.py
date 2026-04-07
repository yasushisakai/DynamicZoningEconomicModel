from __future__ import annotations

from pathlib import Path

from .model import compare_scenarios, flatten_results
from .plotting import generate_all_figures
from .reporting import write_results_summary
from .scenarios import default_demand_params, default_scenarios


def run_model(output_dir: str | Path = "outputs") -> None:
    output_path = Path(output_dir)
    obsolete_outputs = ["utility_frontier.svg"]
    for obsolete in obsolete_outputs:
        obsolete_path = output_path / obsolete
        if obsolete_path.exists():
            obsolete_path.unlink()

    scenarios = default_scenarios()
    demand_params = default_demand_params()
    bundles = compare_scenarios(scenarios, demand_params)
    results = flatten_results(bundles)

    write_results_summary(results, output_path)
    generate_all_figures(bundles, demand_params, output_path)

    print(
        f"Generated {len(bundles)} scenarios, {len(results)} result rows, and wrote outputs to {output_path.resolve()}"
    )
