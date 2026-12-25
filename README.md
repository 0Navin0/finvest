# Margin Compression Valuation Calculator

This project analyzes how a change in a single profit-margin measure affects
revenue, operating profit, P/E, and share price. It uses ratios, so absolute
revenue, cost, earnings, and share-price values are unnecessary.

The canonical function is `analyze_margin_compression`. It separates three
scenarios that should not be mixed in one result:

- `fixed_units`: per-unit production cost and units sold remain unchanged;
  revenue follows the per-unit selling price implied by the margin change.
- `unit_sales_change`: per-unit cost remains fixed, while the user supplies the
  percentage change in units sold. Revenue includes both unit-volume and
  per-unit-price effects.
- `aggregate_revenue_change`: the user supplies total revenue change directly.
  This is a sensitivity scenario; it is not reconciled to unit volume or
  per-unit production cost.

## Use

```python
from forward_pe_calculator import analyze_margin_compression

result = analyze_margin_compression(
    initial_margin=87,
    target_margin=75,
    current_pe=5,
)
```

With neither `unit_sales_change_percent` nor `revenue_change_percent`, the
function selects the `fixed_units` scenario. Supply exactly one of these inputs
to select an alternative scenario:

```python
# Physically consistent unit-volume scenario.
units_result = analyze_margin_compression(
    target_margin=75,
    unit_sales_change_percent=20,
    current_pe=5,
)

# Aggregate revenue sensitivity scenario.
aggregate_result = analyze_margin_compression(
    target_margin=75,
    revenue_change_percent=-20,
    current_pe=5,
    target_pe=6,
)
```

`current_pe` is the known starting valuation multiple and defaults to `5`.
`target_pe` is optional. It is not used to calculate projected P/E; it is only
used for the additional target-multiple price scenario. Margin inputs must be
strictly between 0 and 100, and change inputs must be greater than -100%.

## Result dictionary

Every call returns these keys:

| Key | Meaning |
| --- | --- |
| `scenario` | The selected scenario: `fixed_units`, `unit_sales_change`, or `aggregate_revenue_change`. |
| `initial_margin`, `target_margin` | The user-supplied initial and final margin percentages. |
| `margin_change_percentage_points` | Final margin minus initial margin, in percentage points. 87% to 75% is `-12`. |
| `margin_change_percent` | Relative signed margin change: `(target / initial - 1) * 100`. |
| `current_pe` | Starting P/E used as the baseline for both valuation views. |
| `revenue_index`, `revenue_change_percent` | Projected revenue relative to current revenue indexed at 100, and its percentage change. |
| `operating_profit_index`, `operating_profit_change_percent` | Projected operating profit relative to current operating profit indexed at 100, and its percentage change. The model treats operating profit as earnings. |
| `projected_pe_at_current_price` | P/E after the earnings change if today’s share price remains fixed. |
| `price_change_at_initial_pe_percent` | Share-price change if the P/E remains at `current_pe`; it equals the operating-profit percentage change. |

The unit-based scenarios also return:

| Key | Meaning |
| --- | --- |
| `unit_sales_change_percent` | Supplied unit-sales change; `0` for `fixed_units`. |
| `implied_selling_price_change_percent` | Per-unit selling-price change implied by fixed per-unit cost and the margin movement. |

The aggregate-revenue scenario returns the supplied
`revenue_change_percent` but deliberately does not return unit or per-unit-price
fields, because those quantities are not identified by an aggregate revenue
assumption.

If `target_pe` is supplied, the function additionally returns:

| Key | Meaning |
| --- | --- |
| `target_pe` | User-supplied destination P/E. |
| `price_change_at_target_pe_percent` | Price change after both the earnings movement and the change from `current_pe` to `target_pe`. |

## Reading the valuation views

The result intentionally shows two extremes. `projected_pe_at_current_price`
assumes the market price has not moved yet, so the P/E absorbs the earnings
change. `price_change_at_initial_pe_percent` instead assumes the P/E remains at
the initial multiple, so price absorbs the earnings change. If a `target_pe` is
provided, `price_change_at_target_pe_percent` shows a third valuation outcome.

For example, with an 87% to 75% margin change and fixed units, revenue falls
48%, operating profit falls about 55.17%, and P/E rises from 5 to about 11.15
if price stays fixed. If P/E instead remains 5, the share price falls about
55.17%. With 20% more units sold, revenue falls only 37.6% and operating profit
falls about 46.21%. This illustrates how additional units can partly offset the
per-unit margin compression.

## Compatibility and older helpers

`calculate_margin_compression` remains as a compatibility wrapper for the
previous interface. New work should use `analyze_margin_compression`.
`calculate_required_revenue_increase` and
`calculate_price_change_from_revenue_growth` remain aggregate-revenue helpers;
they are useful for sensitivity analysis but do not derive revenue from units
and per-unit cost.

## Run

Run example scenarios with:

```bash
python3 run_calculator_examples.py
```

Run all automated tests with:

```bash
python3 -m unittest discover -v
```

## Mathematical derivation

The detailed scenario definitions, symbolic derivations, assumptions, and
valuation logic are in
[`docs/margin_compression_derivation.tex`](docs/margin_compression_derivation.tex).
Compile it with:

```bash
pdflatex -output-directory=output/pdf docs/margin_compression_derivation.tex
```
