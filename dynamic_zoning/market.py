from __future__ import annotations

import math

from .types import DemandParams, EffectiveSupply, MarketEquilibrium, SupplyParams


def validate_demand(params: DemandParams) -> None:
    if params.intercept <= 0.0:
        raise ValueError("demand intercept must be positive")
    if params.slope <= 0.0:
        raise ValueError("demand slope must be positive")


def validate_supply(params: SupplyParams | EffectiveSupply) -> None:
    if params.slope <= 0.0:
        raise ValueError("supply slope must be positive")
    if params.cap <= 0.0:
        raise ValueError("supply cap must be positive")


def effective_supply_params(params: SupplyParams) -> EffectiveSupply:
    validate_supply(params)
    return EffectiveSupply(intercept=params.intercept, slope=params.slope, cap=params.cap)


def demand_price(quantity: float, params: DemandParams) -> float:
    return params.intercept - (params.slope * quantity)


def supply_price(quantity: float, effective_supply: EffectiveSupply) -> float:
    return effective_supply.intercept + (effective_supply.slope * quantity)


def unconstrained_equilibrium(
    effective_supply: EffectiveSupply, demand_params: DemandParams
) -> tuple[float, float]:
    quantity = (demand_params.intercept - effective_supply.intercept) / (
        demand_params.slope + effective_supply.slope
    )
    quantity = max(0.0, quantity)
    price = demand_price(quantity, demand_params)
    return quantity, price


def solve_market_equilibrium(
    demand_params: DemandParams, supply_params: SupplyParams | EffectiveSupply
) -> MarketEquilibrium:
    validate_demand(demand_params)
    effective_supply = (
        supply_params
        if isinstance(supply_params, EffectiveSupply)
        else effective_supply_params(supply_params)
    )
    validate_supply(effective_supply)

    unconstrained_quantity, unconstrained_price = unconstrained_equilibrium(
        effective_supply, demand_params
    )

    cap_binds = unconstrained_quantity > effective_supply.cap
    if cap_binds:
        quantity = effective_supply.cap
        price = demand_price(quantity, demand_params)
    else:
        quantity = unconstrained_quantity
        price = unconstrained_price

    if quantity < 0.0 or price < 0.0 or not math.isfinite(quantity) or not math.isfinite(price):
        raise RuntimeError("market equilibrium produced invalid values")

    return MarketEquilibrium(
        quantity=quantity,
        price=price,
        unconstrained_quantity=unconstrained_quantity,
        unconstrained_price=unconstrained_price,
        cap_binds=cap_binds,
        effective_supply=effective_supply,
    )
