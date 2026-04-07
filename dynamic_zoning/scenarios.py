from __future__ import annotations

from .types import DemandParams, Scenario, ScheduleParams, SupplyParams, UtilityParams


def default_utility(alpha: float = 0.55) -> UtilityParams:
    return UtilityParams(alpha=alpha)


def default_demand_params() -> DemandParams:
    return DemandParams(intercept=240.0, slope=1.8)


def baseline_reference_supply() -> SupplyParams:
    return SupplyParams(intercept=55.0, slope=3.6, cap=20.0)


def default_scenarios() -> list[Scenario]:
    utility = default_utility()
    return [
        Scenario(
            name="baseline",
            utility=utility,
            schedule=ScheduleParams(
                kind="linear",
                min_space=1.05,
                max_space=2.45,
                min_public_goods=0.75,
                max_public_goods=1.35,
                curvature=1.0,
            ),
            supply=baseline_reference_supply(),
        ),
        Scenario(
            name="moderate",
            utility=utility,
            schedule=ScheduleParams(
                kind="convex",
                min_space=0.8,
                max_space=2.1,
                min_public_goods=0.95,
                max_public_goods=2.1,
                curvature=1.85,
            ),
            supply=SupplyParams(intercept=55.0, slope=2.2, cap=44.0),
        ),
        Scenario(
            name="aggressive",
            utility=utility,
            schedule=ScheduleParams(
                kind="saturating",
                min_space=0.55,
                max_space=1.75,
                min_public_goods=1.15,
                max_public_goods=3.2,
                curvature=2.4,
            ),
            supply=SupplyParams(intercept=55.0, slope=1.3, cap=90.0),
        ),
    ]
