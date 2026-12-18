"""Run a few illustrative calculator scenarios from the command line.

Usage:
    python3 run_calculator_examples.py
"""

from forward_pe_calculator import calculate_margin_compression


def main() -> None:
    for target_margin in (80, 75, 70, 50, 30):
        result = calculate_margin_compression(target_margin)
        print(
            f"Gross margin: {target_margin}% | "
            f"Revenue: {result['revenue_change_percent']:.2f}% | "
            f"Operating profit: {result['operating_profit_change_percent']:.2f}% | "
            f"Projected P/E: {result['projected_pe']:.2f} | "
            f"Price change: {result['price_change_percent']:.2f}% | "
            f"Recommendation: {result['recommendation']}"
        )


if __name__ == "__main__":
    main()
