"""Small valuation calculators.

The functions in this module intentionally use ratios rather than company-specific
dollar figures, so they can be reused as additional valuation helpers are added.
"""

from typing import Dict, Union


def calculate_margin_compression(
    target_gross_margin: float,
    initial_gross_margin: float = 87.0,
    current_pe: float = 5.0,
    future_target_pe: float = 20.0,
    margin_of_safety: float = 10.0,
) -> Dict[str, Union[float, str]]:
    """Estimate revenue, profit, valuation, and price changes from lower margin.

    Assumptions:
    - Per-chip production cost stays constant.
    - Unit volume stays constant.
    - Operating profit equals gross profit (no other operating costs or taxes).
    - The share price stays constant when deriving the resulting P/E.
    - The future share price is estimated from ``future_target_pe`` times the
      projected operating profit.

    The returned *_index values use the initial situation as 100.  For example,
    an ``operating_profit_index`` of 60 means operating profit is 60% of its
    initial value. ``projected_pe`` is the P/E implied by the new margin at
    today's share price; ``future_target_pe`` is the valuation multiple the
    user expects in the future. The recommendation is ``"buy"`` when estimated
    price upside meets the requested margin of safety, otherwise ``"sell"``.
    """
    if not 0 < initial_gross_margin < 100:
        raise ValueError("initial_gross_margin must be greater than 0 and below 100")
    if not 0 < target_gross_margin < 100:
        raise ValueError("target_gross_margin must be greater than 0 and below 100")
    if current_pe <= 0:
        raise ValueError("current_pe must be greater than 0")
    if future_target_pe <= 0:
        raise ValueError("future_target_pe must be greater than 0")
    if margin_of_safety < 0:
        raise ValueError("margin_of_safety cannot be negative")

    initial_margin = initial_gross_margin / 100
    target_margin = target_gross_margin / 100

    # Set initial revenue to 1. Its fixed cost is therefore 1 - initial_margin.
    fixed_cost = 1 - initial_margin
    target_revenue = fixed_cost / (1 - target_margin)
    initial_operating_profit = initial_margin
    target_operating_profit = target_revenue * target_margin

    revenue_factor = target_revenue
    operating_profit_factor = target_operating_profit / initial_operating_profit
    projected_pe = current_pe / operating_profit_factor
    future_price_factor = future_target_pe / projected_pe
    price_change_percent = (future_price_factor - 1) * 100
    recommendation = "buy" if price_change_percent >= margin_of_safety else "sell"

    return {
        "initial_gross_margin": initial_gross_margin,
        "target_gross_margin": target_gross_margin,
        "current_pe": current_pe,
        "revenue_index": revenue_factor * 100,
        "revenue_change_percent": (revenue_factor - 1) * 100,
        "operating_profit_index": operating_profit_factor * 100,
        "operating_profit_change_percent": (operating_profit_factor - 1) * 100,
        "projected_pe": projected_pe,
        "future_target_pe": future_target_pe,
        "price_change_percent": price_change_percent,
        "margin_of_safety": margin_of_safety,
        "recommendation": recommendation,
    }

