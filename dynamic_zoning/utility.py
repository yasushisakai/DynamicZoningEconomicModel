from __future__ import annotations

import math


def cobb_douglas_utility(space: float, public_goods: float, alpha: float) -> float:
    if not 0.0 < alpha < 1.0:
        raise ValueError("alpha must be between 0 and 1")
    if space <= 0.0 or public_goods <= 0.0:
        raise ValueError("space and public_goods must be positive")
    return (space ** alpha) * (public_goods ** (1.0 - alpha))


def log_utility(space: float, public_goods: float, alpha: float) -> float:
    if not 0.0 < alpha < 1.0:
        raise ValueError("alpha must be between 0 and 1")
    if space <= 0.0 or public_goods <= 0.0:
        raise ValueError("space and public_goods must be positive")
    return alpha * math.log(space) + (1.0 - alpha) * math.log(public_goods)
