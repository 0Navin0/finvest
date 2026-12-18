"""Tests for forward_pe_calculator."""

import unittest

from forward_pe_calculator import calculate_margin_compression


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


if __name__ == "__main__":
    unittest.main()
