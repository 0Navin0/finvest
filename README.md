# Margin Compression Valuation Calculator

This project models a chip maker whose per-chip production cost and unit volume
are fixed while its gross margin changes. It estimates the resulting percentage
change in revenue and operating profit, the P/E implied at today's stock price,
and a possible future stock-price change based on a future target P/E.

The current calculator treats operating profit as gross profit. It excludes
other operating expenses, taxes, debt, and changes in share count. The `buy` or
`sell` label is only a mechanical comparison between estimated upside and the
chosen margin of safety; it is not investment advice.

## Use

The implemented function is
[`calculate_margin_compression`](forward_pe_calculator.py):

```python
from forward_pe_calculator import calculate_margin_compression

result = calculate_margin_compression(
    target_gross_margin=75,
    current_pe=5,
    future_target_pe=20,
    margin_of_safety=10,
)
```

`future_target_pe` defaults to `20` and `margin_of_safety` defaults to `10`.
Run example scenarios with:

```bash
python3 run_calculator_examples.py
```

Run all automated tests with:

```bash
python3 -m unittest discover -v
```

## Mathematical derivation

The conceptual derivation, definitions, and valuation logic are in
[`docs/margin_compression_derivation.tex`](docs/margin_compression_derivation.tex).
Compile it with a LaTeX engine to create the PDF:

```bash
pdflatex -output-directory=output/pdf docs/margin_compression_derivation.tex
```
