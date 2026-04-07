from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class UtilityParams:
    alpha: float


@dataclass(frozen=True)
class ScheduleParams:
    kind: str
    min_space: float
    max_space: float
    min_public_goods: float
    max_public_goods: float
    curvature: float = 2.0


@dataclass(frozen=True)
class DemandParams:
    intercept: float
    slope: float


@dataclass(frozen=True)
class SupplyParams:
    intercept: float
    slope: float
    cap: float


@dataclass(frozen=True)
class Scenario:
    name: str
    schedule: ScheduleParams
    utility: UtilityParams
    supply: SupplyParams


@dataclass(frozen=True)
class HouseholdChoice:
    space: float
    public_goods: float
    density: float
    utility: float


@dataclass(frozen=True)
class EffectiveSupply:
    intercept: float
    slope: float
    cap: float


@dataclass(frozen=True)
class MarketEquilibrium:
    quantity: float
    price: float
    unconstrained_quantity: float
    unconstrained_price: float
    cap_binds: bool
    effective_supply: EffectiveSupply


@dataclass(frozen=True)
class ScenarioResult:
    scenario: Scenario
    household: HouseholdChoice
    market: MarketEquilibrium
    mechanism: str = "headline"
    mechanism_label: str = "headline"
    plot_subtitle: str = ""


@dataclass(frozen=True)
class ScenarioBundle:
    headline: ScenarioResult
    mechanism_views: list[ScenarioResult] = field(default_factory=list)
