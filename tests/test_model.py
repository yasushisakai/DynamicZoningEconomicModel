from __future__ import annotations

import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from dynamic_zoning.market import solve_market_equilibrium
from dynamic_zoning.model import compare_scenarios, flatten_results
from dynamic_zoning.policy import solve_household_choice, with_alpha
from dynamic_zoning.runner import run_model
from dynamic_zoning.scenarios import (
    baseline_reference_supply,
    default_demand_params,
    default_scenarios,
)
from dynamic_zoning.types import DemandParams, SupplyParams


class DynamicZoningModelTests(unittest.TestCase):
    def setUp(self) -> None:
        self.scenarios = default_scenarios()
        self.demand_params = default_demand_params()
        self.bundles = compare_scenarios(self.scenarios, self.demand_params)
        self.headline = {bundle.headline.scenario.name: bundle.headline for bundle in self.bundles}

    def test_higher_space_preference_increases_space_choice(self) -> None:
        base = self.scenarios[1]
        low_alpha_choice = solve_household_choice(with_alpha(base, 0.40))
        high_alpha_choice = solve_household_choice(with_alpha(base, 0.70))

        self.assertGreater(high_alpha_choice.space, low_alpha_choice.space)
        self.assertLess(high_alpha_choice.public_goods, low_alpha_choice.public_goods)

    def test_higher_public_goods_preference_reduces_space_choice(self) -> None:
        base = self.scenarios[1]
        space_pref = solve_household_choice(with_alpha(base, 0.68))
        goods_pref = solve_household_choice(with_alpha(base, 0.35))

        self.assertLess(goods_pref.space, space_pref.space)
        self.assertGreater(goods_pref.public_goods, space_pref.public_goods)

    def test_headline_binding_pattern_matches_targets(self) -> None:
        baseline = self.headline["baseline"].market
        moderate = self.headline["moderate"].market
        aggressive = self.headline["aggressive"].market

        self.assertTrue(baseline.cap_binds)
        self.assertTrue(moderate.cap_binds)
        self.assertFalse(aggressive.cap_binds)
        self.assertGreater(
            baseline.unconstrained_quantity - baseline.quantity,
            moderate.unconstrained_quantity - moderate.quantity,
        )
        self.assertAlmostEqual(
            aggressive.quantity, aggressive.unconstrained_quantity, places=6
        )

    def test_supply_slopes_fall_with_more_aggressive_zoning(self) -> None:
        baseline = self.headline["baseline"].market.effective_supply.slope
        moderate = self.headline["moderate"].market.effective_supply.slope
        aggressive = self.headline["aggressive"].market.effective_supply.slope

        self.assertGreater(baseline, moderate)
        self.assertGreater(moderate, aggressive)

    def test_permissive_scenario_raises_quantity(self) -> None:
        self.assertGreater(
            self.headline["moderate"].market.quantity,
            self.headline["baseline"].market.quantity,
        )
        self.assertGreater(
            self.headline["aggressive"].market.quantity,
            self.headline["moderate"].market.quantity,
        )

    def test_mechanism_views_hold_the_other_feature_fixed(self) -> None:
        reference = baseline_reference_supply()
        for bundle in self.bundles:
            cap_view = next(view for view in bundle.mechanism_views if view.mechanism == "cap_shift")
            elasticity_view = next(
                view for view in bundle.mechanism_views if view.mechanism == "elasticity_shift"
            )

            self.assertEqual(cap_view.market.effective_supply.slope, reference.slope)
            self.assertEqual(cap_view.market.effective_supply.cap, bundle.headline.scenario.supply.cap)
            self.assertEqual(elasticity_view.market.effective_supply.cap, reference.cap)
            self.assertEqual(
                elasticity_view.market.effective_supply.slope,
                bundle.headline.scenario.supply.slope,
            )

    def test_outputs_are_generated_reproducibly(self) -> None:
        with TemporaryDirectory() as tmpdir:
            run_model(tmpdir)
            output_dir = Path(tmpdir)
            expected_files = {
                "scenario_summary.json",
                "scenario_summary.csv",
                "policy_baseline.svg",
                "policy_moderate.svg",
                "policy_aggressive.svg",
                "market_baseline.svg",
                "market_moderate.svg",
                "market_aggressive.svg",
                "scenario_comparison.svg",
            }
            self.assertEqual(expected_files, {path.name for path in output_dir.iterdir()})

    def test_summary_rows_include_mechanism_views(self) -> None:
        results = flatten_results(self.bundles)
        self.assertEqual(9, len(results))
        self.assertEqual(
            {"headline", "cap_shift", "elasticity_shift"},
            {result.mechanism for result in results},
        )

    def test_invalid_params_raise(self) -> None:
        invalid_demand = DemandParams(intercept=10.0, slope=-0.5)
        with self.assertRaises(ValueError):
            solve_market_equilibrium(invalid_demand, baseline_reference_supply())

        with self.assertRaises(ValueError):
            solve_market_equilibrium(
                self.demand_params, SupplyParams(intercept=5.0, slope=-1.0, cap=10.0)
            )


if __name__ == "__main__":
    unittest.main()
