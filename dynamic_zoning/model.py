from __future__ import annotations

from .market import solve_market_equilibrium
from .policy import solve_household_choice
from .types import DemandParams, Scenario, ScenarioBundle, ScenarioResult, SupplyParams


def evaluate_scenario(scenario: Scenario, demand_params: DemandParams) -> ScenarioResult:
    household = solve_household_choice(scenario)
    market = solve_market_equilibrium(demand_params, scenario.supply)
    return ScenarioResult(
        scenario=scenario,
        household=household,
        market=market,
        mechanism="headline",
        mechanism_label="headline",
        plot_subtitle="Full scenario with cap and elasticity shifted together",
    )


def build_mechanism_views(
    scenario: Scenario, household, demand_params: DemandParams, reference_supply: SupplyParams
) -> list[ScenarioResult]:
    cap_only_supply = SupplyParams(
        intercept=reference_supply.intercept,
        slope=reference_supply.slope,
        cap=scenario.supply.cap,
    )
    elasticity_only_supply = SupplyParams(
        intercept=reference_supply.intercept,
        slope=scenario.supply.slope,
        cap=reference_supply.cap,
    )
    return [
        ScenarioResult(
            scenario=scenario,
            household=household,
            market=solve_market_equilibrium(demand_params, cap_only_supply),
            mechanism="cap_shift",
            mechanism_label="cap shift only",
            plot_subtitle="Cap changes while slope stays at the baseline reference",
        ),
        ScenarioResult(
            scenario=scenario,
            household=household,
            market=solve_market_equilibrium(demand_params, elasticity_only_supply),
            mechanism="elasticity_shift",
            mechanism_label="elasticity shift only",
            plot_subtitle="Slope changes while cap stays at the baseline reference",
        ),
    ]


def compare_scenarios(
    scenarios: list[Scenario], demand_params: DemandParams
) -> list[ScenarioBundle]:
    reference_supply = scenarios[0].supply
    bundles: list[ScenarioBundle] = []
    for scenario in scenarios:
        headline = evaluate_scenario(scenario, demand_params)
        mechanism_views = build_mechanism_views(
            scenario, headline.household, demand_params, reference_supply
        )
        bundles.append(ScenarioBundle(headline=headline, mechanism_views=mechanism_views))
    return bundles


def flatten_results(bundles: list[ScenarioBundle]) -> list[ScenarioResult]:
    results: list[ScenarioResult] = []
    for bundle in bundles:
        results.append(bundle.headline)
        results.extend(bundle.mechanism_views)
    return results
