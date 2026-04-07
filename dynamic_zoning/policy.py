from __future__ import annotations

from dataclasses import replace

import numpy as np
from scipy.optimize import minimize_scalar

from .types import HouseholdChoice, Scenario, ScheduleParams
from .utility import cobb_douglas_utility, log_utility


def validate_schedule(schedule: ScheduleParams) -> None:
    if schedule.min_space <= 0.0 or schedule.max_space <= schedule.min_space:
        raise ValueError("schedule space bounds must be positive and increasing")
    if schedule.min_public_goods <= 0.0 or schedule.max_public_goods <= schedule.min_public_goods:
        raise ValueError("public-goods bounds must be positive and increasing")
    if schedule.kind not in {"linear", "convex", "saturating"}:
        raise ValueError(f"unsupported schedule kind: {schedule.kind}")
    if schedule.curvature <= 0.0:
        raise ValueError("schedule curvature must be positive")


def public_goods_from_space(space: float, schedule: ScheduleParams) -> float:
    validate_schedule(schedule)
    if not schedule.min_space <= space <= schedule.max_space:
        raise ValueError("space is outside the schedule domain")

    span = schedule.max_space - schedule.min_space
    normalized = (space - schedule.min_space) / span
    goods_span = schedule.max_public_goods - schedule.min_public_goods

    if schedule.kind == "linear":
        factor = 1.0 - normalized
    elif schedule.kind == "convex":
        factor = 1.0 - (normalized ** schedule.curvature)
    else:
        factor = (1.0 - normalized) ** (1.0 / schedule.curvature)

    public_goods = schedule.min_public_goods + goods_span * factor
    return float(np.clip(public_goods, schedule.min_public_goods, schedule.max_public_goods))


def feasible_frontier(schedule: ScheduleParams, points: int = 250) -> tuple[np.ndarray, np.ndarray]:
    validate_schedule(schedule)
    spaces = np.linspace(schedule.min_space, schedule.max_space, points)
    goods = np.array([public_goods_from_space(space, schedule) for space in spaces])
    return spaces, goods


def solve_household_choice(scenario: Scenario) -> HouseholdChoice:
    validate_schedule(scenario.schedule)

    def objective(space: float) -> float:
        public_goods = public_goods_from_space(space, scenario.schedule)
        return -log_utility(space, public_goods, scenario.utility.alpha)

    optimum = minimize_scalar(
        objective,
        bounds=(scenario.schedule.min_space, scenario.schedule.max_space),
        method="bounded",
    )
    if not optimum.success:
        raise RuntimeError(f"household optimization failed for {scenario.name}")

    space = float(optimum.x)
    public_goods = public_goods_from_space(space, scenario.schedule)
    density = 1.0 / space
    utility = cobb_douglas_utility(space, public_goods, scenario.utility.alpha)
    return HouseholdChoice(space=space, public_goods=public_goods, density=density, utility=utility)


def with_alpha(scenario: Scenario, alpha: float) -> Scenario:
    return replace(scenario, utility=replace(scenario.utility, alpha=alpha))
