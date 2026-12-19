# Investment Risk & Performance Analytics

A reproducible portfolio risk and performance demonstrator for three
constant-mix strategies, built with Python, optional SQL Server and a
four-page Power BI report in PBIP/PBIR text format.

> **Demonstration data only.** All 15 instruments, prices and FX rates are
> simulated. The benchmark is labelled **MSCI World (simulated)** throughout.
> Results are illustrative, are not live market performance and are not
> investment advice.

[![Portfolio Overview — Power BI report on simulated data](docs/images/01_overview.png)](docs/images/01_overview.png)

*Real Power BI Desktop capture of the Overview page, using the simulated
data described below. Click the image to enlarge.*

## What this project demonstrates

- A deterministic, local data pipeline with no proprietary server required.
- Multi-asset portfolio construction in EUR with explicit FX conversion.
- Performance and market-risk calculations implemented and unit-tested in
  Python.
- Benchmark-relative analysis with both arithmetic active return and the
  geometric difference in annualised returns.
- A Power BI semantic model and report stored as reviewable text files
  (PBIP/PBIR/TMDL), rather than only as an opaque PBIX binary.
- Optional SQL Server schema and checks for a Microsoft reporting
  environment.

## Strategies and universe

The simulated universe contains 15 instruments: global, US, European and
Swiss equities; global aggregate, euro government, euro corporate, Swiss
franc and emerging-market bonds; euro cash; gold; and listed real estate.

| Strategy | Equity | Fixed income | Other | Profile |
|---|---:|---:|---:|---|
| Conservative | 22% | 66% | 12% | Capital preservation tilt |
| Balanced | 48% | 41% | 11% | Balanced growth and income |
| Growth | 77% | 11% | 12% | Long-term capital growth |

Target weights are validated to sum to 100%. Portfolios are modelled as
daily rebalanced constant-mix strategies. Transaction costs, taxes, fees,
liquidity constraints and market holidays are not modelled.

## Results from the seeded simulation

Period: 1 January 2021 to 31 December 2025, 1,304 daily return observations.
Base currency: EUR. Annualisation: 252 business days. Risk-free assumption
for Sharpe ratios: 2% per year.

| Entity | Annualised return | Cumulative return | Volatility | Sharpe | Max drawdown |
|---|---:|---:|---:|---:|---:|
| Conservative | 3.46% | 19.24% | 4.72% | 0.32 | -7.86% |
| Balanced | 4.60% | 26.21% | 8.97% | 0.33 | -17.14% |
| Growth | 5.60% | 32.56% | 14.60% | 0.31 | -27.37% |
| MSCI World (simulated) | 5.36% | 31.01% | 18.16% | 0.27 | -36.37% |

Benchmark-relative results:

| Strategy | Tracking error | Arithmetic active return | Geometric return difference | Information ratio | Beta |
|---|---:|---:|---:|---:|---:|
| Conservative | 14.84% | -3.36% | -1.90% | -0.23 | 0.20 |
| Balanced | 9.98% | -1.97% | -0.76% | -0.20 | 0.47 |
| Growth | 5.44% | -0.35% | +0.24% | -0.07 | 0.78 |

The benchmark is a simulated 100% equity index, while Conservative and
Balanced hold substantial fixed-income allocations. Their negative active
returns and high tracking errors therefore reflect a deliberate benchmark
mismatch as much as strategy performance. Growth illustrates why conventions
matter: its arithmetic active return is slightly negative, while its
geometric annualised return is slightly above the benchmark.

## Methodology

The full formulas and conventions are documented in
[`docs/methodology.md`](docs/methodology.md). In summary:

- Prices and FX have an explicit base date of 31 December 2020, producing
  exactly 1,304 returns from 2021 through 2025.
- FX is quoted as foreign-currency units per euro. EUR returns use
  `(1 + local return) / (1 + FX return) - 1`.
- Annualised return is geometric.
- Volatility is the sample standard deviation of daily returns multiplied by
  √252.
- Historical one-day VaR and Expected Shortfall use the positive-loss
  convention and linear type-7 quantiles.
- Maximum drawdown is measured from the running peak of the wealth index,
  including initial capital.
- Sharpe ratio uses a 2% annual risk-free assumption converted
  geometrically to a daily rate.
- Tracking error is the annualised sample standard deviation of daily active
  returns.
- Information ratio uses arithmetic annualised active return divided by
  tracking error.
- Beta is covariance with the benchmark divided by benchmark variance.

### Simulation calibration

Random factor, FX and idiosyncratic shocks are standardised over the full
sample so that realised factor means and volatilities match the documented
assumptions. This makes the demonstration stable and interpretable across
runs. It is a demonstrator calibration, not a forecast, a backtest or a claim
about future markets. The seed is fixed at `42`.

## Architecture

```text
Python simulation + risk engine
        │
        ├── data/powerbi/*.csv  (typed in Power Query with en-GB)
        ├── data/powerbi/manifest.json  (seed, counts, SHA-256 hashes)
        ├── Power BI PBIP/PBIR report
        └── optional SQL Server schema and checks
```

Transformations and calculations are performed upstream in Python. Power BI
is the presentation layer; Power Query only reads the CSV files and applies
explicit types with the `en-GB` culture. This avoids locale-dependent decimal
and date interpretation.

## Reproduce the data

Requirements: Python 3.11 or later. The financial pipeline uses only the
Python standard library.

```powershell
python -m src.build_demo
python -m unittest discover -s tests -v
```

Generated files are written to `data/powerbi/`:

- `dim_instrument.csv`
- `dim_portfolio.csv`
- `portfolio_weights.csv`
- `asset_class_allocation.csv`
- `daily_performance.csv`
- `portfolio_metrics.csv`
- `annual_performance.csv`
- `benchmark_metrics.csv`
- `instrument_prices_eur.csv`
- `fx_rates.csv`
- `manifest.json`

The manifest records the seed, period, observation count, simulated-data
status, row counts and SHA-256 hash of every CSV.

## Open the Power BI report

Requirements: Power BI Desktop with PBIP/PBIR project support.

1. Open `powerbi/investment-risk-performance.pbip`.
2. When prompted for the `FolderPath` parameter, enter the absolute path to
   this repository's `data\powerbi` folder, for example
   `C:\path\to\investment-risk-performance-analytics\data\powerbi`.
3. Refresh once and allow all queries to complete.
4. Check the control values: Growth annualised return **5.60%**, volatility
   **14.60%**, Sharpe **0.31**, maximum drawdown **-27.37%**.

The report contains four English pages:

1. **Overview** — return, volatility, Sharpe, drawdown, wealth index and
   strategy snapshot.
2. **Performance** — cumulative and calendar-year performance.
3. **Risk Analysis** — volatility, historical VaR, Expected Shortfall and
   drawdown history.
4. **Benchmark Comparison** — tracking error, active return conventions,
   information ratio, beta and correlation.

The semantic model uses an independent `DimDate` calendar to avoid circular
dependencies, `en-GB` formatting and explicit Power Query types. The report
backgrounds are 3840×2160 images; charts, cards and tables are native Power
BI visuals placed over those backgrounds.

### Report captures

The images below are real Power BI Desktop captures of the four report
pages, refreshed from the simulated data in this repository. Click any
image to enlarge it. To recapture them after a design or data change, see
[`docs/powerbi-capture-checklist.md`](docs/powerbi-capture-checklist.md).

[![Overview — Power BI report on simulated data](docs/images/01_overview.png)](docs/images/01_overview.png)

[![Performance — Power BI report on simulated data](docs/images/02_performance.png)](docs/images/02_performance.png)

[![Risk Analysis — Power BI report on simulated data](docs/images/03_risk_analysis.png)](docs/images/03_risk_analysis.png)

[![Benchmark Comparison — Power BI report on simulated data](docs/images/04_benchmark_comparison.png)](docs/images/04_benchmark_comparison.png)

## Optional SQL Server layer

SQL Server is not required to run the demonstration. If you want the
original Microsoft data-layer architecture:

1. Run `sql/01_create_database_schema.sql` in SQL Server Management Studio
   or `sqlcmd`.
2. Load the generated CSV files into the corresponding `analytics` tables
   with your preferred bulk-load tool.
3. Run `sql/02_checks.sql` to verify weights, counts and duplicates.

The SQL scripts are provided as a documented schema and check layer. They
were not executed against a live SQL Server instance during this rebuild.

## Repository structure

```text
.
├── data/powerbi/       Generated simulated data and manifest
├── docs/               Methodology, audit, recapture note, report captures
├── powerbi/            PBIP/PBIR report and semantic model
├── sql/                Optional SQL Server schema and checks
├── src/                Simulation and risk engine
├── tests/              Unit and pipeline tests
└── tools/              Report background and PBIP builder
```

## Rebuild the report backgrounds

The financial pipeline has no third-party dependency. Rebuilding the
3840×2160 report backgrounds requires Pillow:

```powershell
python -m pip install -r requirements-dev.txt
python tools/build_powerbi_report.py
```

## Limitations

- All market data are simulated and calibrated for demonstration.
- The benchmark is simulated and does not reproduce MSCI index methodology,
  constituents, dividends or licensing.
- Portfolios are rebalanced daily to constant weights without costs.
- No taxes, management fees, transaction costs, bid–ask spreads, liquidity
  constraints, corporate actions or market-holiday calendars are modelled.
- VaR and Expected Shortfall are historical one-day measures only; they are
  not regulatory capital calculations.
- The SQL Server layer is optional and was not live-tested in this rebuild.
- The report captures show the seeded simulated dataset. If the data or
  design changes, refresh the report in Power BI Desktop and recapture the
  four pages before updating the README images.

## Confidentiality

No client data, personal data, credentials or live market data are included.
The project is designed to demonstrate method and implementation quality on
simulated data. In a client environment, the same approach should run inside
the client's approved infrastructure, with human validation before any
external distribution.

## Licence

No licence is granted. All rights reserved. Please contact the author via
GitHub before reusing the code, report design or documentation.
