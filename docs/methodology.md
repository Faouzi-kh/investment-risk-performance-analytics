# Methodology and conventions

## Data generation

- Base date: 31 December 2020.
- Return dates: business days from 1 January 2021 to 31 December 2025.
- Observations: 1,304 daily returns.
- Seed: 42.
- Universe: 15 simulated instruments.
- Strategies: Conservative, Balanced and Growth, each with target weights
  validated to sum to 100%.
- Benchmark: `SIM_MSCI_WORLD`, displayed as “MSCI World (simulated)”.
- Base currency: EUR.

Equity and bond factors, FX shocks and idiosyncratic shocks are generated
from normal distributions and standardised over the full sample. This
calibration keeps realised factor means and volatilities close to the
documented assumptions while preserving a non-trivial path, drawdowns and
cross-sectional dispersion. It is a demonstration device, not a market
forecast or an investable backtest.

## FX conversion

FX rates are quoted as foreign-currency units per euro:

- EUR/USD means USD per EUR.
- EUR/CHF means CHF per EUR.

For a foreign-currency asset, the EUR return is:

```text
(1 + local return) / (1 + FX return) - 1
```

where FX return is the change in foreign-currency units per euro. A rise in
EUR/USD therefore reduces the EUR value of a USD asset, all else equal.

## Portfolio returns

Each strategy is a constant-mix portfolio:

```text
portfolio return on day t = Σ target weight × instrument EUR return on day t
```

This implies daily rebalancing back to target weights. Transaction costs,
taxes, fees, cash drag, settlement delays and liquidity constraints are not
modelled.

## Performance

- Daily return: simple return.
- Wealth index: base 100 at 31 December 2020, compounded daily.
- Cumulative return: final wealth index / 100 − 1.
- Annualised return: geometric,
  `(1 + cumulative return)^(252 / observations) − 1`.
- Calendar-year return: compounded daily returns within the year.

## Risk

- Annualised volatility: sample standard deviation of daily returns × √252.
- Historical VaR at confidence `c`: negative of the `(1 − c)` quantile of
  daily returns, reported as a positive loss.
- Historical Expected Shortfall: negative average of daily returns at or
  below the VaR quantile, reported as a positive loss.
- Quantiles use linear interpolation, equivalent to the common type-7
  definition.
- Drawdown: wealth index divided by its running maximum, minus one. Initial
  capital is included in the running maximum.
- Maximum drawdown: minimum drawdown over the period.
- Sharpe ratio: mean daily excess return divided by sample standard
  deviation of daily excess returns, multiplied by √252. The annual
  risk-free assumption is 2%, converted geometrically to a daily rate.

VaR and Expected Shortfall are one-day historical measures. They are not
regulatory capital, margin or liquidity calculations.

## Benchmark-relative metrics

Daily active return is portfolio return minus benchmark return.

- Tracking error: sample standard deviation of daily active returns × √252.
- Arithmetic active return: mean daily active return × 252.
- Geometric return difference: portfolio geometric annualised return minus
  benchmark geometric annualised return.
- Information ratio: arithmetic active return / tracking error.
- Beta: covariance of portfolio and benchmark returns divided by benchmark
  variance.
- Correlation: Pearson correlation of daily returns.
- Up/down capture: geometric mean daily return of the portfolio on
  benchmark up/down days divided by the corresponding benchmark geometric
  mean daily return.

Arithmetic active return and geometric return difference can have different
signs when volatility differs materially. Both are reported so that the
reader is not shown only the more flattering convention.

## Benchmark mismatch

The simulated benchmark is 100% equity. Conservative and Balanced contain
large fixed-income allocations, so high tracking error and negative active
return are expected when equities perform well. Benchmark-relative metrics
for those strategies should be read as exposure diagnostics, not as a
complete assessment of whether the strategy met a capital-preservation or
balanced objective.
