from __future__ import annotations

from pathlib import Path

import numpy as np

from .market import demand_price, supply_price
from .policy import feasible_frontier
from .types import DemandParams, ScenarioBundle, ScenarioResult


PALETTE = {
    "background": "#f7f4ea",
    "panel": "#fffdf7",
    "grid": "#d7d0c0",
    "text": "#1f2933",
    "baseline": "#7a3b1d",
    "moderate": "#2c6e49",
    "aggressive": "#0b4f6c",
    "accent": "#c46210",
    "demand": "#8f2d56",
    "supply": "#2a6f97",
    "cap": "#5c677d",
}


def _map_point(
    x: float,
    y: float,
    x_min: float,
    x_max: float,
    y_min: float,
    y_max: float,
    width: int,
    height: int,
    padding: int,
) -> tuple[float, float]:
    x_ratio = 0.0 if x_max == x_min else (x - x_min) / (x_max - x_min)
    y_ratio = 0.0 if y_max == y_min else (y - y_min) / (y_max - y_min)
    px = padding + x_ratio * (width - 2 * padding)
    py = height - padding - y_ratio * (height - 2 * padding)
    return px, py


def _polyline_path(
    xs: np.ndarray,
    ys: np.ndarray,
    x_min: float,
    x_max: float,
    y_min: float,
    y_max: float,
    width: int,
    height: int,
    padding: int,
) -> str:
    points = [
        _map_point(float(x), float(y), x_min, x_max, y_min, y_max, width, height, padding)
        for x, y in zip(xs, ys)
    ]
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in points)


def _svg_frame(title: str, subtitle: str, body: str, width: int, height: int) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<rect width="100%" height="100%" fill="{PALETTE["background"]}" />
<rect x="24" y="24" width="{width - 48}" height="{height - 48}" rx="18" fill="{PALETTE["panel"]}" stroke="{PALETTE["grid"]}" />
<text x="48" y="64" font-family="Georgia, serif" font-size="28" fill="{PALETTE["text"]}">{title}</text>
<text x="48" y="92" font-family="Verdana, sans-serif" font-size="16" fill="{PALETTE["text"]}" opacity="0.82">{subtitle}</text>
{body}
</svg>
"""


def _grid_lines(
    x_ticks: list[float],
    y_ticks: list[float],
    x_min: float,
    x_max: float,
    y_min: float,
    y_max: float,
    width: int,
    height: int,
    padding: int,
) -> str:
    segments = []
    for tick in x_ticks:
        x, _ = _map_point(tick, y_min, x_min, x_max, y_min, y_max, width, height, padding)
        segments.append(
            f'<line x1="{x:.2f}" y1="{padding}" x2="{x:.2f}" y2="{height - padding}" '
            f'stroke="{PALETTE["grid"]}" stroke-width="1" />'
        )
        segments.append(
            f'<text x="{x:.2f}" y="{height - padding + 26}" text-anchor="middle" '
            f'font-family="Verdana, sans-serif" font-size="12" fill="{PALETTE["text"]}">{tick:.0f}</text>'
        )
    for tick in y_ticks:
        _, y = _map_point(x_min, tick, x_min, x_max, y_min, y_max, width, height, padding)
        segments.append(
            f'<line x1="{padding}" y1="{y:.2f}" x2="{width - padding}" y2="{y:.2f}" '
            f'stroke="{PALETTE["grid"]}" stroke-width="1" />'
        )
        segments.append(
            f'<text x="{padding - 12}" y="{y + 4:.2f}" text-anchor="end" '
            f'font-family="Verdana, sans-serif" font-size="12" fill="{PALETTE["text"]}">{tick:.0f}</text>'
        )
    segments.append(
        f'<line x1="{padding}" y1="{height - padding}" x2="{width - padding}" y2="{height - padding}" stroke="{PALETTE["text"]}" stroke-width="2" />'
    )
    segments.append(
        f'<line x1="{padding}" y1="{padding}" x2="{padding}" y2="{height - padding}" stroke="{PALETTE["text"]}" stroke-width="2" />'
    )
    return "".join(segments)


def _legend(entries: list[tuple[str, str]], x: int, y: int) -> str:
    parts = []
    current_y = y
    for color, label in entries:
        parts.append(f'<rect x="{x}" y="{current_y - 12}" width="18" height="18" fill="{color}" rx="3" />')
        parts.append(
            f'<text x="{x + 28}" y="{current_y + 2}" font-family="Verdana, sans-serif" font-size="13" fill="{PALETTE["text"]}">{label}</text>'
        )
        current_y += 24
    return "".join(parts)


def generate_policy_figure(result: ScenarioResult, output_path: Path) -> None:
    width = 900
    height = 600
    padding = 90
    schedule = result.scenario.schedule
    spaces, goods = feasible_frontier(schedule, points=320)

    contour_levels = [1.0, 1.2, 1.4, 1.6]
    contour_lines = []
    for level in contour_levels:
        contour_y = np.array(
            [
                (level / (space ** result.scenario.utility.alpha))
                ** (1.0 / (1.0 - result.scenario.utility.alpha))
                for space in spaces
            ]
        )
        valid = (contour_y >= schedule.min_public_goods * 0.6) & (
            contour_y <= schedule.max_public_goods * 1.15
        )
        if np.count_nonzero(valid) > 8:
            contour_lines.append(
                f'<polyline fill="none" stroke="{PALETTE["accent"]}" stroke-opacity="0.35" stroke-width="2" '
                f'points="{_polyline_path(spaces[valid], contour_y[valid], schedule.min_space, schedule.max_space, schedule.min_public_goods * 0.6, schedule.max_public_goods * 1.15, width, height, padding)}" />'
            )

    x_min, x_max = schedule.min_space, schedule.max_space
    y_min, y_max = schedule.min_public_goods * 0.6, schedule.max_public_goods * 1.15
    choice_x, choice_y = _map_point(
        result.household.space, result.household.public_goods, x_min, x_max, y_min, y_max, width, height, padding
    )

    body = _grid_lines(
        list(np.round(np.linspace(x_min, x_max, 5), 2)),
        list(np.round(np.linspace(y_min, y_max, 5), 2)),
        x_min,
        x_max,
        y_min,
        y_max,
        width,
        height,
        padding,
    )
    body += "".join(contour_lines)
    body += (
        f'<polyline fill="none" stroke="{PALETTE[result.scenario.name]}" stroke-width="4" '
        f'points="{_polyline_path(spaces, goods, x_min, x_max, y_min, y_max, width, height, padding)}" />'
    )
    body += f'<circle cx="{choice_x:.2f}" cy="{choice_y:.2f}" r="7" fill="{PALETTE["text"]}" />'
    body += (
        f'<text x="{choice_x + 12:.2f}" y="{choice_y - 10:.2f}" font-family="Verdana, sans-serif" font-size="13" fill="{PALETTE["text"]}">'
        f'optimum ({result.household.space:.2f}, {result.household.public_goods:.2f})</text>'
    )
    body += '<text x="450" y="560" text-anchor="middle" font-family="Verdana, sans-serif" font-size="14" fill="#1f2933">space</text>'
    body += '<text x="28" y="310" transform="rotate(-90 28 310)" text-anchor="middle" font-family="Verdana, sans-serif" font-size="14" fill="#1f2933">public goods</text>'
    body += _legend(
        [
            (PALETTE[result.scenario.name], "policy feasibility frontier"),
            (PALETTE["accent"], "utility contours"),
        ],
        640,
        120,
    )

    svg = _svg_frame(
        f"Policy Schedule: {result.scenario.name.title()}",
        f"{result.scenario.schedule.kind.title()} frontier with chosen bundle",
        body,
        width,
        height,
    )
    output_path.write_text(svg, encoding="utf-8")


def _market_panel(
    result: ScenarioResult,
    demand_params: DemandParams,
    x_origin: int,
    y_origin: int,
    panel_width: int,
    panel_height: int,
    x_max: float,
    y_max: float,
) -> str:
    padding = 55
    quantities = np.linspace(0.0, x_max, 280)
    demand = np.array([max(0.0, demand_price(q, demand_params)) for q in quantities])
    supply = np.array([max(0.0, supply_price(q, result.market.effective_supply)) for q in quantities])

    local = ""
    local += f'<rect x="{x_origin}" y="{y_origin}" width="{panel_width}" height="{panel_height}" rx="14" fill="#fffaf0" stroke="{PALETTE["grid"]}" />'
    local += (
        f'<text x="{x_origin + 24}" y="{y_origin + 34}" font-family="Georgia, serif" font-size="22" fill="{PALETTE["text"]}">{result.mechanism_label.title()}</text>'
    )
    local += (
        f'<text x="{x_origin + 24}" y="{y_origin + 58}" font-family="Verdana, sans-serif" font-size="12" fill="{PALETTE["text"]}" opacity="0.8">{result.plot_subtitle}</text>'
    )

    x_min = 0.0
    y_min = 0.0
    grid = _grid_lines(
        list(np.linspace(0.0, x_max, 5)),
        list(np.linspace(0.0, y_max, 5)),
        x_min,
        x_max,
        y_min,
        y_max,
        panel_width,
        panel_height,
        padding,
    )
    local += f'<g transform="translate({x_origin},{y_origin})">{grid}'
    local += (
        f'<polyline fill="none" stroke="{PALETTE["demand"]}" stroke-width="4" '
        f'points="{_polyline_path(quantities, demand, x_min, x_max, y_min, y_max, panel_width, panel_height, padding)}" />'
    )
    local += (
        f'<polyline fill="none" stroke="{PALETTE["supply"]}" stroke-width="4" '
        f'points="{_polyline_path(quantities, supply, x_min, x_max, y_min, y_max, panel_width, panel_height, padding)}" />'
    )
    cap_x, _ = _map_point(
        result.market.effective_supply.cap,
        y_min,
        x_min,
        x_max,
        y_min,
        y_max,
        panel_width,
        panel_height,
        padding,
    )
    local += (
        f'<line x1="{cap_x:.2f}" y1="{padding}" x2="{cap_x:.2f}" y2="{panel_height - padding}" '
        f'stroke="{PALETTE["cap"]}" stroke-dasharray="8 6" stroke-width="3" />'
    )
    eq_x, eq_y = _map_point(
        result.market.quantity,
        result.market.price,
        x_min,
        x_max,
        y_min,
        y_max,
        panel_width,
        panel_height,
        padding,
    )
    local += f'<circle cx="{eq_x:.2f}" cy="{eq_y:.2f}" r="7" fill="{PALETTE["text"]}" />'
    local += (
        f'<text x="{eq_x + 10:.2f}" y="{eq_y - 10:.2f}" font-family="Verdana, sans-serif" font-size="11" fill="{PALETTE["text"]}">'
        f'Q={result.market.quantity:.1f}, P={result.market.price:.1f}</text>'
    )
    local += (
        f'<text x="{panel_width - 24}" y="{panel_height - 22}" text-anchor="end" font-family="Verdana, sans-serif" font-size="11" fill="{PALETTE["text"]}">'
        f'cap={result.market.effective_supply.cap:.1f} | slope={result.market.effective_supply.slope:.1f} | binds={str(result.market.cap_binds).lower()}</text>'
    )
    local += "</g>"
    return local


def generate_paired_market_figure(
    bundle: ScenarioBundle, demand_params: DemandParams, output_path: Path
) -> None:
    width = 1400
    height = 700
    x_max = demand_params.intercept / demand_params.slope
    y_max = demand_params.intercept * 1.05

    body = _legend(
        [
            (PALETTE["demand"], "demand"),
            (PALETTE["supply"], "effective supply"),
            (PALETTE["cap"], "hard cap"),
        ],
        1120,
        120,
    )
    body += _market_panel(bundle.mechanism_views[0], demand_params, 50, 130, 620, 500, x_max, y_max)
    body += _market_panel(bundle.mechanism_views[1], demand_params, 710, 130, 620, 500, x_max, y_max)

    body += (
        f'<text x="700" y="660" text-anchor="middle" font-family="Verdana, sans-serif" font-size="14" fill="{PALETTE["text"]}">'
        f'Common axes across scenarios to make cap and slope comparisons visually meaningful</text>'
    )
    svg = _svg_frame(
        f"Market Views: {bundle.headline.scenario.name.title()}",
        "Two isolated mechanisms for the same policy scenario",
        body,
        width,
        height,
    )
    output_path.write_text(svg, encoding="utf-8")


def generate_comparison_figure(results: list[ScenarioResult], output_path: Path) -> None:
    headline = [result for result in results if result.mechanism == "headline"]
    width = 900
    height = 600
    chart_left = 120
    chart_right = 820
    chart_top = 130
    chart_bottom = 500
    max_value = max(
        max(result.market.quantity for result in headline),
        max(result.market.price for result in headline),
        max(result.market.effective_supply.cap for result in headline),
    )
    scale = (chart_bottom - chart_top) / max_value if max_value else 1.0

    body = ""
    for tick in np.linspace(0.0, max_value, 6):
        y = chart_bottom - tick * scale
        body += f'<line x1="{chart_left}" y1="{y:.2f}" x2="{chart_right}" y2="{y:.2f}" stroke="{PALETTE["grid"]}" />'
        body += f'<text x="{chart_left - 14}" y="{y + 4:.2f}" text-anchor="end" font-family="Verdana, sans-serif" font-size="12" fill="{PALETTE["text"]}">{tick:.0f}</text>'

    cluster_width = (chart_right - chart_left) / len(headline)
    bar_width = 46
    for idx, result in enumerate(headline):
        base_x = chart_left + idx * cluster_width + 34
        bars = [
            ("quantity", result.market.quantity, PALETTE[result.scenario.name]),
            ("cap", result.market.effective_supply.cap, PALETTE["cap"]),
            ("slope x20", result.market.effective_supply.slope * 20.0, PALETTE["supply"]),
        ]
        for offset, (label, value, color) in enumerate(bars):
            x = base_x + offset * (bar_width + 10)
            height_px = value * scale
            y = chart_bottom - height_px
            body += f'<rect x="{x}" y="{y:.2f}" width="{bar_width}" height="{height_px:.2f}" fill="{color}" rx="4" />'
            body += f'<text x="{x + bar_width / 2:.2f}" y="{chart_bottom + 18}" text-anchor="middle" font-family="Verdana, sans-serif" font-size="10" fill="{PALETTE["text"]}">{label}</text>'
        body += f'<text x="{base_x + 80:.2f}" y="{chart_bottom + 44}" text-anchor="middle" font-family="Verdana, sans-serif" font-size="13" fill="{PALETTE["text"]}">{result.scenario.name}</text>'

    body += _legend(
        [
            (PALETTE["baseline"], "quantity bars by scenario"),
            (PALETTE["cap"], "cap bars"),
            (PALETTE["supply"], "slope bars (scaled)"),
        ],
        620,
        120,
    )
    svg = _svg_frame(
        "Scenario Comparison",
        "Headline scenario outcomes with cap and supply-slope contrast",
        body,
        width,
        height,
    )
    output_path.write_text(svg, encoding="utf-8")


def generate_all_figures(
    bundles: list[ScenarioBundle], demand_params: DemandParams, output_dir: Path
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)

    for bundle in bundles:
        name = bundle.headline.scenario.name
        generate_policy_figure(bundle.headline, output_dir / f"policy_{name}.svg")
        generate_paired_market_figure(bundle, demand_params, output_dir / f"market_{name}.svg")

    generate_comparison_figure(
        [bundle.headline for bundle in bundles], output_dir / "scenario_comparison.svg"
    )
