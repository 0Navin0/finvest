"""Tests for forward_pe_calculator."""

import unittest

from forward_pe_calculator import (
    analyze_margin_compression,
    calculate_fixed_margin_revenue_price_change,
    calculate_margin_compression,
    calculate_price_change_from_revenue_growth,
    calculate_required_revenue_increase,
)


class CalculateMarginCompressionTests(unittest.TestCase):
    def test_87_to_75_percent_margin(self) -> None:
        result = calculate_margin_compression(target_gross_margin=75)

        self.assertAlmostEqual(result["revenue_change_percent"], -48.0)
        self.assertAlmostEqual(result["operating_profit_change_percent"], -55.17241379)
        self.assertAlmostEqual(result["projected_pe"], 11.15384615)
        self.assertAlmostEqual(result["price_change_percent"], 79.31034483)
        self.assertEqual(result["recommendation"], "buy")

    def test_custom_current_pe(self) -> None:
        result = calculate_margin_compression(
            target_gross_margin=80,
            current_pe=10,
        )

        self.assertAlmostEqual(result["projected_pe"], 16.73076923)

    def test_margin_of_safety_can_result_in_sell(self) -> None:
        result = calculate_margin_compression(
            target_gross_margin=75,
            future_target_pe=10,
            margin_of_safety=10,
        )

        self.assertAlmostEqual(result["price_change_percent"], -10.34482759)
        self.assertEqual(result["recommendation"], "sell")

    def test_invalid_margin_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            calculate_margin_compression(target_gross_margin=100)


class SamePeMarginOffsetTests(unittest.TestCase):
    def test_required_revenue_increase_offsets_margin_fall(self) -> None:
        result = calculate_required_revenue_increase(
            initial_margin=87,
            target_margin=75,
        )

        self.assertAlmostEqual(result["required_revenue_increase_percent"], 16.0)
        self.assertAlmostEqual(result["margin_change_percentage_points"], -12)
        self.assertAlmostEqual(result["margin_change_percent"], -13.79310345)

    def test_revenue_growth_returns_same_pe_price_change(self) -> None:
        result = calculate_price_change_from_revenue_growth(
            initial_margin=87,
            target_margin=75,
            revenue_growth_percent=10,
        )

        self.assertAlmostEqual(result["price_change_percent"], -5.17241379)

    def test_required_growth_keeps_price_unchanged(self) -> None:
        growth = calculate_required_revenue_increase(87, 75)[
            "required_revenue_increase_percent"
        ]
        result = calculate_price_change_from_revenue_growth(87, 75, growth)

        self.assertAlmostEqual(result["price_change_percent"], 0.0)

    def test_growth_of_negative_100_percent_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            calculate_price_change_from_revenue_growth(87, 75, -100)


class FixedMarginRevenuePriceChangeTests(unittest.TestCase):
    def test_same_pe_price_change_equals_revenue_change(self) -> None:
        result = calculate_fixed_margin_revenue_price_change(12.5)

        self.assertAlmostEqual(result["same_pe_price_change_percent"], 12.5)
        self.assertNotIn("target_pe_price_change_percent", result)

    def test_target_pe_price_change_includes_revaluation(self) -> None:
        result = calculate_fixed_margin_revenue_price_change(
            revenue_change_percent=10,
            current_pe=5,
            target_pe=6,
        )

        self.assertAlmostEqual(result["same_pe_price_change_percent"], 10)
        self.assertAlmostEqual(result["target_pe_price_change_percent"], 32)

    def test_nonpositive_target_pe_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            calculate_fixed_margin_revenue_price_change(10, target_pe=0)


class AnalyzeMarginCompressionTests(unittest.TestCase):
    def test_fixed_units_is_the_default_scenario(self) -> None:
        result = analyze_margin_compression(target_margin=75)

        self.assertEqual(result["scenario"], "fixed_units")
        self.assertAlmostEqual(result["revenue_change_percent"], -48)
        self.assertAlmostEqual(result["operating_profit_change_percent"], -55.17241379)
        self.assertAlmostEqual(result["projected_pe_at_current_price"], 11.15384615)
        self.assertAlmostEqual(result["price_change_at_initial_pe_percent"], -55.17241379)

    def test_unit_growth_changes_revenue_and_profit_consistently(self) -> None:
        result = analyze_margin_compression(
            target_margin=75,
            unit_sales_change_percent=20,
        )

        self.assertEqual(result["scenario"], "unit_sales_change")
        self.assertAlmostEqual(result["implied_selling_price_change_percent"], -48)
        self.assertAlmostEqual(result["revenue_change_percent"], -37.6)
        self.assertAlmostEqual(result["operating_profit_change_percent"], -46.20689655)

    def test_aggregate_revenue_scenario_is_explicit(self) -> None:
        result = analyze_margin_compression(
            target_margin=75,
            revenue_change_percent=10,
            target_pe=6,
        )

        self.assertEqual(result["scenario"], "aggregate_revenue_change")
        self.assertAlmostEqual(result["operating_profit_change_percent"], -5.17241379)
        self.assertAlmostEqual(result["projected_pe_at_current_price"], 5.27272727)
        self.assertAlmostEqual(result["price_change_at_initial_pe_percent"], -5.17241379)
        self.assertAlmostEqual(result["price_change_at_target_pe_percent"], 13.79310345)

    def test_unit_and_aggregate_revenue_inputs_cannot_be_combined(self) -> None:
        with self.assertRaises(ValueError):
            analyze_margin_compression(
                target_margin=75,
                unit_sales_change_percent=10,
                revenue_change_percent=10,
            )


if __name__ == "__main__":
    unittest.main()
