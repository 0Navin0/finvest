"""Small valuation calculators.

The functions in this module intentionally use ratios rather than company-specific
dollar figures, so they can be reused as additional valuation helpers are added.
"""

from typing import Dict, Optional, Union


def _validate_margin(margin: float, name: str) -> None:
    """Validate a percentage margin used by the percentage-based helpers."""
    if not 0 < margin < 100:
        raise ValueError(f"{name} must be greater than 0 and below 100")


def _margin_change(initial_margin: float, target_margin: float) -> Dict[str, float]:
    """Return margin movement in percentage points and relative percentage."""
    return {
        "margin_change_percentage_points": target_margin - initial_margin,
        "margin_change_percent": (target_margin / initial_margin - 1) * 100,
    }


def calculate_required_revenue_increase(
    initial_margin: float,
    target_margin: float,
) -> Dict[str, float]:
    """Calculate revenue growth needed to preserve price at an unchanged P/E.

    With a constant P/E and share count, holding the share price unchanged
    requires earnings to be unchanged.  This helper treats earnings as revenue
    times the single model margin, so the required revenue factor is
    ``initial_margin / target_margin``.
    """
    _validate_margin(initial_margin, "initial_margin")
    _validate_margin(target_margin, "target_margin")

    revenue_factor = initial_margin / target_margin
    return {
        "initial_margin": initial_margin,
        "target_margin": target_margin,
        **_margin_change(initial_margin, target_margin),
        "required_revenue_index": revenue_factor * 100,
        "required_revenue_increase_percent": (revenue_factor - 1) * 100,
    }


def calculate_price_change_from_revenue_growth(
    initial_margin: float,
    target_margin: float,
    revenue_growth_percent: float,
) -> Dict[str, float]:
    """Calculate the same-P/E share-price change from margin and revenue moves.

    Revenue growth is relative to current revenue.  The result is a percentage
    change in share price and does not require a current share-price value.
    """
    _validate_margin(initial_margin, "initial_margin")
    _validate_margin(target_margin, "target_margin")
    if revenue_growth_percent <= -100:
        raise ValueError("revenue_growth_percent must be greater than -100")

    revenue_factor = 1 + revenue_growth_percent / 100
    earnings_factor = revenue_factor * target_margin / initial_margin
    return {
        "initial_margin": initial_margin,
        "target_margin": target_margin,
        **_margin_change(initial_margin, target_margin),
        "revenue_growth_percent": revenue_growth_percent,
        "earnings_index": earnings_factor * 100,
        "earnings_change_percent": (earnings_factor - 1) * 100,
        "price_change_percent": (earnings_factor - 1) * 100,
    }


def calculate_fixed_margin_revenue_price_change(
    revenue_change_percent: float,
    current_pe: float = 5.0,
    target_pe: Optional[float] = None,
) -> Dict[str, float]:
    """Calculate the share-price effect of revenue change at a fixed margin.

    The same-P/E result equals the revenue change because fixed margin makes
    earnings change in proportion to revenue. When ``target_pe`` is supplied,
    the result additionally includes the price change after the P/E moves from
    ``current_pe`` to ``target_pe``.
    """
    if revenue_change_percent <= -100:
        raise ValueError("revenue_change_percent must be greater than -100")
    if current_pe <= 0:
        raise ValueError("current_pe must be greater than 0")
    if target_pe is not None and target_pe <= 0:
        raise ValueError("target_pe must be greater than 0")

    revenue_factor = 1 + revenue_change_percent / 100
    result: Dict[str, float] = {
        "revenue_change_percent": revenue_change_percent,
        "same_pe_price_change_percent": revenue_change_percent,
    }
    if target_pe is not None:
        target_pe_price_factor = revenue_factor * target_pe / current_pe
        result["current_pe"] = current_pe
        result["target_pe"] = target_pe
        result["target_pe_price_change_percent"] = (
            target_pe_price_factor - 1
        ) * 100

    return result


def analyze_margin_compression(
    target_margin: float,
    initial_margin: float = 87.0,
    current_pe: float = 5.0,
    unit_sales_change_percent: Optional[float] = None,
    revenue_change_percent: Optional[float] = None,
    target_pe: Optional[float] = None,
) -> Dict[str, Union[float, str]]:
    """Analyze a margin change under one explicitly selected revenue scenario.

    With ``unit_sales_change_percent`` (or neither change input), the model
    holds per-unit production cost fixed and derives revenue from unit volume
    and the selling price implied by the two margins. With
    ``revenue_change_percent``, the supplied aggregate revenue movement is an
    override; it is not reconciled to unit volume or per-unit cost. The two
    inputs are mutually exclusive.

    The result always reports (1) projected P/E if today's share price is held
    fixed and (2) price change if the current P/E is held fixed. Supplying
    ``target_pe`` adds the price change after a move to that multiple.
    """
    _validate_margin(initial_margin, "initial_margin")
    _validate_margin(target_margin, "target_margin")
    if current_pe <= 0:
        raise ValueError("current_pe must be greater than 0")
    if unit_sales_change_percent is not None and revenue_change_percent is not None:
        raise ValueError(
            "unit_sales_change_percent and revenue_change_percent are mutually exclusive"
        )
    if unit_sales_change_percent is not None and unit_sales_change_percent <= -100:
        raise ValueError("unit_sales_change_percent must be greater than -100")
    if revenue_change_percent is not None and revenue_change_percent <= -100:
        raise ValueError("revenue_change_percent must be greater than -100")
    if target_pe is not None and target_pe <= 0:
        raise ValueError("target_pe must be greater than 0")

    initial_margin_fraction = initial_margin / 100
    target_margin_fraction = target_margin / 100
    result: Dict[str, Union[float, str]] = {
        "initial_margin": initial_margin,
        "target_margin": target_margin,
        **_margin_change(initial_margin, target_margin),
        "current_pe": current_pe,
    }

    if revenue_change_percent is not None:
        revenue_factor = 1 + revenue_change_percent / 100
        operating_profit_factor = (
            revenue_factor * target_margin_fraction / initial_margin_fraction
        )
        result.update(
            {
                "scenario": "aggregate_revenue_change",
                "revenue_change_percent": revenue_change_percent,
            }
        )
    else:
        units_change = unit_sales_change_percent or 0.0
        unit_sales_factor = 1 + units_change / 100
        selling_price_factor = (1 - initial_margin_fraction) / (
            1 - target_margin_fraction
        )
        revenue_factor = unit_sales_factor * selling_price_factor
        operating_profit_factor = (
            unit_sales_factor
            * target_margin_fraction
            / (1 - target_margin_fraction)
            * (1 - initial_margin_fraction)
            / initial_margin_fraction
        )
        result.update(
            {
                "scenario": (
                    "fixed_units"
                    if unit_sales_change_percent is None
                    else "unit_sales_change"
                ),
                "unit_sales_change_percent": units_change,
                "implied_selling_price_change_percent": (selling_price_factor - 1)
                * 100,
            }
        )

    projected_pe = current_pe / operating_profit_factor
    result.update(
        {
            "revenue_index": revenue_factor * 100,
            "revenue_change_percent": (revenue_factor - 1) * 100,
            "operating_profit_index": operating_profit_factor * 100,
            "operating_profit_change_percent": (operating_profit_factor - 1) * 100,
            "projected_pe_at_current_price": projected_pe,
            "price_change_at_initial_pe_percent": (operating_profit_factor - 1)
            * 100,
        }
    )
    if target_pe is not None:
        target_pe_price_factor = operating_profit_factor * target_pe / current_pe
        result["target_pe"] = target_pe
        result["price_change_at_target_pe_percent"] = (
            target_pe_price_factor - 1
        ) * 100

    return result


def calculate_margin_compression(
    target_gross_margin: float,
    initial_gross_margin: float = 87.0,
    current_pe: float = 5.0,
    future_target_pe: float = 20.0,
    margin_of_safety: float = 10.0,
    revenue_growth_percent: Optional[float] = None,
) -> Dict[str, Union[float, str]]:
    """Compatibility wrapper for the former margin-compression interface.

    New code should use :func:`analyze_margin_compression`, which keeps the
    unit-based and aggregate-revenue scenarios separate.
    """
    if future_target_pe <= 0:
        raise ValueError("future_target_pe must be greater than 0")
    if margin_of_safety < 0:
        raise ValueError("margin_of_safety cannot be negative")

    result = analyze_margin_compression(
        target_margin=target_gross_margin,
        initial_margin=initial_gross_margin,
        current_pe=current_pe,
        revenue_change_percent=revenue_growth_percent,
        target_pe=future_target_pe,
    )
    price_change_percent = result["price_change_at_target_pe_percent"]
    result.update(
        {
            "initial_gross_margin": initial_gross_margin,
            "target_gross_margin": target_gross_margin,
            "projected_pe": result["projected_pe_at_current_price"],
            "future_target_pe": future_target_pe,
            "price_change_percent": price_change_percent,
            "margin_of_safety": margin_of_safety,
            "recommendation": (
                "buy" if price_change_percent >= margin_of_safety else "sell"
            ),
        }
    )
    return result

