"""Build the fully reproducible simulated dataset and Power BI exports.

No database, network access or third-party package is required.  The fixed
seed, explicit base date and sorted reference data make every run identical.
All instruments, prices, FX rates and portfolios are simulated.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import statistics
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

try:  # Supports both `python -m src.build_demo` and direct execution.
    from .risk_engine import benchmark_metrics, drawdown_series, portfolio_metrics
except ImportError:  # pragma: no cover - exercised by the documented CLI
    from risk_engine import benchmark_metrics, drawdown_series, portfolio_metrics

SEED = 42
BASE_DATE = date(2020, 12, 31)
START_DATE = date(2021, 1, 1)
END_DATE = date(2025, 12, 31)
RISK_FREE_RATE = 0.02
BENCHMARK_SYMBOL = "SIM_MSCI_WORLD"
BENCHMARK_NAME = "MSCI World (simulated)"


@dataclass(frozen=True)
class Instrument:
    symbol: str
    name: str
    asset_class: str
    region: str
    currency: str
    annual_drift: float
    annual_volatility: float
    equity_beta: float
    bond_beta: float
    is_benchmark: bool = False


INSTRUMENTS = [
    Instrument(BENCHMARK_SYMBOL, BENCHMARK_NAME, "Equity", "Global", "USD", 0.070, 0.160, 1.00, 0.00, True),
    Instrument("SIM_SP500", "S&P 500 (simulated)", "Equity", "United States", "USD", 0.076, 0.180, 1.05, 0.00),
    Instrument("SIM_STOXX600", "STOXX Europe 600 (simulated)", "Equity", "Europe", "EUR", 0.067, 0.185, 0.95, 0.00),
    Instrument("SIM_EQ_TECH", "Global technology equities (simulated)", "Equity", "Global", "USD", 0.085, 0.230, 1.15, 0.00),
    Instrument("SIM_EQ_HEALTH", "Healthcare equities (simulated)", "Equity", "Global", "USD", 0.070, 0.170, 0.85, 0.00),
    Instrument("SIM_EQ_FIN", "Financial equities (simulated)", "Equity", "Europe", "EUR", 0.068, 0.200, 1.05, 0.00),
    Instrument("SIM_EQ_SWISS", "Swiss equities (simulated)", "Equity", "Switzerland", "CHF", 0.065, 0.150, 0.80, 0.00),
    Instrument("SIM_AGG", "Global aggregate bonds (simulated)", "Fixed income", "Global", "USD", 0.028, 0.055, -0.08, 0.90),
    Instrument("SIM_EUR_GOV", "Euro government bonds (simulated)", "Fixed income", "Euro area", "EUR", 0.024, 0.045, -0.05, 1.00),
    Instrument("SIM_EUR_CORP", "Euro corporate bonds (simulated)", "Fixed income", "Euro area", "EUR", 0.030, 0.055, 0.08, 0.85),
    Instrument("SIM_CHF_BOND", "Swiss franc bonds (simulated)", "Fixed income", "Switzerland", "CHF", 0.016, 0.035, -0.03, 0.75),
    Instrument("SIM_EM_BOND", "Emerging-market bonds (simulated)", "Fixed income", "Emerging markets", "USD", 0.038, 0.070, 0.18, 0.65),
    Instrument("SIM_CASH_EUR", "Euro cash (simulated)", "Cash", "Euro area", "EUR", 0.018, 0.003, 0.00, 0.00),
    Instrument("SIM_GOLD", "Gold (simulated)", "Commodity", "Global", "USD", 0.045, 0.140, 0.05, 0.00),
    Instrument("SIM_REIT", "Listed real estate (simulated)", "Real estate", "Europe", "EUR", 0.058, 0.160, 0.75, 0.10),
]

PORTFOLIOS = {
    "Conservative": {
        "risk_profile": "Capital preservation tilt",
        "weights": {
            "SIM_SP500": 0.05, "SIM_STOXX600": 0.07, "SIM_EQ_TECH": 0.02,
            "SIM_EQ_HEALTH": 0.04, "SIM_EQ_FIN": 0.02, "SIM_EQ_SWISS": 0.02,
            "SIM_AGG": 0.18, "SIM_EUR_GOV": 0.25, "SIM_EUR_CORP": 0.15,
            "SIM_CHF_BOND": 0.05, "SIM_EM_BOND": 0.03, "SIM_CASH_EUR": 0.10,
            "SIM_GOLD": 0.01, "SIM_REIT": 0.01,
        },
    },
    "Balanced": {
        "risk_profile": "Balanced growth and income",
        "weights": {
            "SIM_SP500": 0.14, "SIM_STOXX600": 0.13, "SIM_EQ_TECH": 0.06,
            "SIM_EQ_HEALTH": 0.06, "SIM_EQ_FIN": 0.05, "SIM_EQ_SWISS": 0.04,
            "SIM_AGG": 0.12, "SIM_EUR_GOV": 0.12, "SIM_EUR_CORP": 0.10,
            "SIM_CHF_BOND": 0.03, "SIM_EM_BOND": 0.04, "SIM_CASH_EUR": 0.05,
            "SIM_GOLD": 0.03, "SIM_REIT": 0.03,
        },
    },
    "Growth": {
        "risk_profile": "Long-term capital growth",
        "weights": {
            "SIM_SP500": 0.24, "SIM_STOXX600": 0.18, "SIM_EQ_TECH": 0.13,
            "SIM_EQ_HEALTH": 0.09, "SIM_EQ_FIN": 0.07, "SIM_EQ_SWISS": 0.06,
            "SIM_AGG": 0.03, "SIM_EUR_GOV": 0.02, "SIM_EUR_CORP": 0.04,
            "SIM_EM_BOND": 0.02, "SIM_GOLD": 0.05, "SIM_REIT": 0.07,
        },
    },
}


def business_days(start: date = START_DATE, end: date = END_DATE) -> list[date]:
    days: list[date] = []
    current = start
    while current <= end:
        if current.weekday() < 5:
            days.append(current)
        current += timedelta(days=1)
    return days


def _normal(rng: random.Random, mean: float, volatility: float) -> float:
    return rng.gauss(mean, volatility)


def simulate() -> dict:
    """Generate local-currency returns, FX and EUR returns deterministically."""
    dates = business_days()
    rng = random.Random(SEED)
    equity_mean = 0.070 / 252
    equity_vol = 0.160 / math.sqrt(252)
    bond_mean = 0.025 / 252
    bond_vol = 0.045 / math.sqrt(252)

    # Full-sample standardisation is a deliberate demonstrator calibration:
    # the realised factor means/volatilities match the stated assumptions,
    # while the path, drawdowns and cross-sectional dispersion remain random.
    def standardise(values: list[float]) -> list[float]:
        mean = statistics.fmean(values)
        deviation = statistics.pstdev(values)
        return [(value - mean) / deviation for value in values]

    equity_shocks_raw = [rng.gauss(0, 1) for _ in dates]
    bond_shocks_raw = [
        -0.20 * shock + math.sqrt(1 - 0.20**2) * rng.gauss(0, 1)
        for shock in equity_shocks_raw
    ]
    usd_shocks_raw = [
        -0.20 * shock + math.sqrt(1 - 0.20**2) * rng.gauss(0, 1)
        for shock in equity_shocks_raw
    ]
    chf_shocks_raw = [
        -0.10 * shock + math.sqrt(1 - 0.10**2) * rng.gauss(0, 1)
        for shock in equity_shocks_raw
    ]
    equity_shocks = standardise(equity_shocks_raw)
    bond_shocks = standardise(bond_shocks_raw)
    equity_factor = [equity_mean + equity_vol * shock for shock in equity_shocks]
    bond_factor = [bond_mean + bond_vol * shock for shock in bond_shocks]
    fx_returns = {
        "EUR/USD": [
            math.exp(0.005 / 252 + 0.060 / math.sqrt(252) * shock) - 1
            for shock in standardise(usd_shocks_raw)
        ],
        "EUR/CHF": [
            math.exp(0.040 / math.sqrt(252) * shock) - 1
            for shock in standardise(chf_shocks_raw)
        ],
    }

    fx_rates = {"EUR/USD": [1.20], "EUR/CHF": [1.08]}
    for pair, returns in fx_returns.items():
        for value in returns:
            fx_rates[pair].append(fx_rates[pair][-1] * (1 + value))

    local_returns: dict[str, list[float]] = {}
    eur_returns: dict[str, list[float]] = {}
    for instrument in INSTRUMENTS:
        explained_variance = (
            (instrument.equity_beta * 0.160) ** 2
            + (instrument.bond_beta * 0.045) ** 2
            + 2
            * instrument.equity_beta
            * instrument.bond_beta
            * (-0.20)
            * 0.160
            * 0.045
        )
        idiosyncratic_vol = math.sqrt(
            max(instrument.annual_volatility**2 - explained_variance, 0.0)
        ) / math.sqrt(252)
        idiosyncratic_raw = [rng.gauss(0, 1) for _ in dates]
        idiosyncratic_mean = statistics.fmean(idiosyncratic_raw)
        idiosyncratic_deviation = statistics.pstdev(idiosyncratic_raw)
        idiosyncratic_shocks = [
            (value - idiosyncratic_mean) / idiosyncratic_deviation
            for value in idiosyncratic_raw
        ]
        returns: list[float] = []
        for index in range(len(dates)):
            if instrument.is_benchmark:
                value = equity_factor[index]
            else:
                value = (
                    instrument.annual_drift / 252
                    + instrument.equity_beta * (equity_factor[index] - equity_mean)
                    + instrument.bond_beta * (bond_factor[index] - bond_mean)
                    + idiosyncratic_vol * idiosyncratic_shocks[index]
                )
            returns.append(max(value, -0.99))
        local_returns[instrument.symbol] = returns

        converted: list[float] = []
        for index, value in enumerate(returns):
            if instrument.currency == "EUR":
                converted.append(value)
            else:
                pair = f"EUR/{instrument.currency}"
                fx_return = fx_returns[pair][index]
                # Local price divided by foreign units per euro.  In return
                # terms this is (1 + local return) / (1 + FX return) - 1.
                converted.append((1 + value) / (1 + fx_return) - 1)
        eur_returns[instrument.symbol] = converted

    portfolio_returns: dict[str, list[float]] = {}
    for name, definition in PORTFOLIOS.items():
        weights = definition["weights"]
        if not math.isclose(sum(weights.values()), 1.0, abs_tol=1e-12):
            raise ValueError(f"Weights for {name} do not sum to 100%.")
        portfolio_returns[name] = [
            sum(weight * eur_returns[symbol][index] for symbol, weight in weights.items())
            for index in range(len(dates))
        ]

    return {
        "dates": dates,
        "fx_rates": fx_rates,
        "fx_returns": fx_returns,
        "local_returns": local_returns,
        "eur_returns": eur_returns,
        "portfolio_returns": portfolio_returns,
    }


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _rolling_volatility(returns: list[float], window: int = 63) -> list[float | None]:
    result: list[float | None] = []
    for index in range(len(returns)):
        if index + 1 < window:
            result.append(None)
        else:
            result.append(
                statistics.stdev(returns[index + 1 - window : index + 1])
                * math.sqrt(252)
            )
    return result


def build(output_dir: Path) -> dict:
    data = simulate()
    dates: list[date] = data["dates"]
    eur_returns: dict[str, list[float]] = data["eur_returns"]
    portfolio_returns: dict[str, list[float]] = data["portfolio_returns"]
    benchmark_returns = eur_returns[BENCHMARK_SYMBOL]

    instrument_rows = [
        {
            "instrument_id": index,
            "symbol": item.symbol,
            "instrument_name": item.name,
            "asset_class": item.asset_class,
            "region": item.region,
            "currency": item.currency,
            "is_benchmark": str(item.is_benchmark).lower(),
            "is_simulated": "true",
        }
        for index, item in enumerate(INSTRUMENTS, start=1)
    ]
    _write_csv(output_dir / "dim_instrument.csv", list(instrument_rows[0]), instrument_rows)

    portfolio_rows = []
    weight_rows = []
    allocation_rows = []
    instrument_by_symbol = {item.symbol: item for item in INSTRUMENTS}
    for portfolio_id, (name, definition) in enumerate(PORTFOLIOS.items(), start=1):
        weights = definition["weights"]
        equity_weight = sum(
            weight
            for symbol, weight in weights.items()
            if instrument_by_symbol[symbol].asset_class == "Equity"
        )
        fixed_income_weight = sum(
            weight
            for symbol, weight in weights.items()
            if instrument_by_symbol[symbol].asset_class == "Fixed income"
        )
        portfolio_rows.append(
            {
                "portfolio_id": portfolio_id,
                "portfolio_name": name,
                "risk_profile": definition["risk_profile"],
                "equity_weight": f"{equity_weight:.10f}",
                "fixed_income_weight": f"{fixed_income_weight:.10f}",
                "other_weight": f"{1 - equity_weight - fixed_income_weight:.10f}",
                "is_simulated": "true",
            }
        )
        by_asset_class: dict[str, float] = {}
        for symbol, weight in sorted(weights.items()):
            item = instrument_by_symbol[symbol]
            weight_rows.append(
                {
                    "portfolio_name": name,
                    "symbol": symbol,
                    "instrument_name": item.name,
                    "asset_class": item.asset_class,
                    "currency": item.currency,
                    "target_weight": f"{weight:.10f}",
                }
            )
            by_asset_class[item.asset_class] = by_asset_class.get(item.asset_class, 0) + weight
        for asset_class, weight in sorted(by_asset_class.items()):
            allocation_rows.append(
                {
                    "portfolio_name": name,
                    "asset_class": asset_class,
                    "target_weight": f"{weight:.10f}",
                }
            )
    _write_csv(output_dir / "dim_portfolio.csv", list(portfolio_rows[0]), portfolio_rows)
    _write_csv(output_dir / "portfolio_weights.csv", list(weight_rows[0]), weight_rows)
    _write_csv(
        output_dir / "asset_class_allocation.csv",
        list(allocation_rows[0]),
        allocation_rows,
    )

    entities = [(name, "Portfolio", values) for name, values in portfolio_returns.items()]
    entities.append((BENCHMARK_NAME, "Benchmark", benchmark_returns))
    daily_rows: list[dict] = []
    annual_rows: list[dict] = []
    metrics_rows: list[dict] = []
    summary: dict[str, dict] = {}

    for entity_name, entity_type, returns in entities:
        wealth = 100.0
        wealth_values: list[float] = []
        for value in returns:
            wealth *= 1 + value
            wealth_values.append(wealth)
        drawdowns = drawdown_series(returns)
        rolling_volatility = _rolling_volatility(returns)
        relative_wealth = 100.0
        benchmark_wealth = 100.0
        for index, (current_date, value) in enumerate(zip(dates, returns)):
            benchmark_wealth *= 1 + benchmark_returns[index]
            relative_wealth = wealth_values[index] / benchmark_wealth * 100
            daily_rows.append(
                {
                    "date": current_date.isoformat(),
                    "entity_name": entity_name,
                    "entity_type": entity_type,
                    "daily_return": f"{value:.10f}",
                    "wealth_index": f"{wealth_values[index]:.10f}",
                    "cumulative_return": f"{wealth_values[index] / 100 - 1:.10f}",
                    "drawdown": f"{drawdowns[index]:.10f}",
                    "rolling_volatility_63d": (
                        "" if rolling_volatility[index] is None
                        else f"{rolling_volatility[index]:.10f}"
                    ),
                    "relative_wealth_index": f"{relative_wealth:.10f}",
                }
            )
        metrics = portfolio_metrics(returns, RISK_FREE_RATE)
        metrics_rows.append(
            {
                "entity_name": entity_name,
                "entity_type": entity_type,
                "start_date": dates[0].isoformat(),
                "end_date": dates[-1].isoformat(),
                "observations": int(metrics["observations"]),
                "cumulative_return": f"{metrics['cumulative_return']:.10f}",
                "annualised_return": f"{metrics['annualised_return']:.10f}",
                "annualised_volatility": f"{metrics['annualised_volatility']:.10f}",
                "var_95_1d": f"{metrics['var_95_1d']:.10f}",
                "var_99_1d": f"{metrics['var_99_1d']:.10f}",
                "expected_shortfall_95_1d": f"{metrics['expected_shortfall_95_1d']:.10f}",
                "expected_shortfall_99_1d": f"{metrics['expected_shortfall_99_1d']:.10f}",
                "maximum_drawdown": f"{metrics['maximum_drawdown']:.10f}",
                "sharpe_ratio": f"{metrics['sharpe_ratio']:.10f}",
                "best_day": f"{metrics['best_day']:.10f}",
                "worst_day": f"{metrics['worst_day']:.10f}",
                "positive_days_pct": f"{metrics['positive_days_pct']:.10f}",
            }
        )
        summary[entity_name] = metrics
        for year in range(2021, 2026):
            year_returns = [
                value for current_date, value in zip(dates, returns)
                if current_date.year == year
            ]
            year_metrics = portfolio_metrics(year_returns, RISK_FREE_RATE)
            annual_rows.append(
                {
                    "year": year,
                    "entity_name": entity_name,
                    "entity_type": entity_type,
                    "annual_return": f"{year_metrics['cumulative_return']:.10f}",
                    "annualised_volatility": f"{year_metrics['annualised_volatility']:.10f}",
                    "maximum_drawdown": f"{year_metrics['maximum_drawdown']:.10f}",
                    "sharpe_ratio": f"{year_metrics['sharpe_ratio']:.10f}",
                }
            )

    _write_csv(output_dir / "daily_performance.csv", list(daily_rows[0]), daily_rows)
    _write_csv(output_dir / "portfolio_metrics.csv", list(metrics_rows[0]), metrics_rows)
    _write_csv(output_dir / "annual_performance.csv", list(annual_rows[0]), annual_rows)

    benchmark_rows = []
    for name, returns in portfolio_returns.items():
        metrics = benchmark_metrics(returns, benchmark_returns)
        benchmark_rows.append(
            {
                "portfolio_name": name,
                "benchmark_name": BENCHMARK_NAME,
                "tracking_error": f"{metrics['tracking_error']:.10f}",
                "annualised_active_return_arithmetic": f"{metrics['annualised_active_return_arithmetic']:.10f}",
                "annualised_return_difference_geometric": f"{metrics['annualised_return_difference_geometric']:.10f}",
                "information_ratio": f"{metrics['information_ratio']:.10f}",
                "beta": f"{metrics['beta']:.10f}",
                "correlation": f"{metrics['correlation']:.10f}",
                "up_capture": f"{metrics['up_capture']:.10f}",
                "down_capture": f"{metrics['down_capture']:.10f}",
            }
        )
        summary[name].update(metrics)
    _write_csv(
        output_dir / "benchmark_metrics.csv",
        list(benchmark_rows[0]),
        benchmark_rows,
    )

    price_rows: list[dict] = []
    for item in INSTRUMENTS:
        local_price = 100.0
        eur_price = 100.0
        price_rows.append(
            {
                "date": BASE_DATE.isoformat(),
                "symbol": item.symbol,
                "currency": item.currency,
                "close_price_local": f"{local_price:.10f}",
                "close_price_eur": f"{eur_price:.10f}",
                "daily_return_eur": "",
                "is_simulated": "true",
            }
        )
        for index, current_date in enumerate(dates):
            local_price *= 1 + data["local_returns"][item.symbol][index]
            eur_price *= 1 + eur_returns[item.symbol][index]
            price_rows.append(
                {
                    "date": current_date.isoformat(),
                    "symbol": item.symbol,
                    "currency": item.currency,
                    "close_price_local": f"{local_price:.10f}",
                    "close_price_eur": f"{eur_price:.10f}",
                    "daily_return_eur": f"{eur_returns[item.symbol][index]:.10f}",
                    "is_simulated": "true",
                }
            )
    _write_csv(output_dir / "instrument_prices_eur.csv", list(price_rows[0]), price_rows)

    fx_rows: list[dict] = []
    all_dates = [BASE_DATE, *dates]
    for pair, rates in data["fx_rates"].items():
        for current_date, rate in zip(all_dates, rates):
            fx_rows.append(
                {
                    "date": current_date.isoformat(),
                    "currency_pair": pair,
                    "exchange_rate": f"{rate:.10f}",
                    "quote_convention": "Foreign currency units per EUR",
                    "is_simulated": "true",
                }
            )
    _write_csv(output_dir / "fx_rates.csv", list(fx_rows[0]), fx_rows)

    manifest = {
        "seed": SEED,
        "base_date": BASE_DATE.isoformat(),
        "start_date": dates[0].isoformat(),
        "end_date": dates[-1].isoformat(),
        "return_observations": len(dates),
        "instruments": len(INSTRUMENTS),
        "portfolios": len(PORTFOLIOS),
        "benchmark": BENCHMARK_NAME,
        "base_currency": "EUR",
        "risk_free_rate_assumption": RISK_FREE_RATE,
        "data_origin": "simulated",
        "files": {},
    }
    for path in sorted(output_dir.glob("*.csv")):
        manifest["files"][path.name] = {
            "rows_excluding_header": len(path.read_text(encoding="utf-8").splitlines()) - 1,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    return {"manifest": manifest, "summary": summary}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/powerbi"),
        help="Directory for generated CSV exports (default: data/powerbi)",
    )
    args = parser.parse_args()
    result = build(args.output_dir)
    manifest = result["manifest"]
    print(
        f"Generated {manifest['return_observations']} return observations, "
        f"{manifest['instruments']} instruments and "
        f"{manifest['portfolios']} portfolios in {args.output_dir}."
    )
    for name in [*PORTFOLIOS, BENCHMARK_NAME]:
        metrics = result["summary"][name]
        print(
            f"{name}: annualised return {metrics['annualised_return']:.2%}, "
            f"volatility {metrics['annualised_volatility']:.2%}, "
            f"Sharpe {metrics['sharpe_ratio']:.2f}, "
            f"max drawdown {metrics['maximum_drawdown']:.2%}"
        )


if __name__ == "__main__":
    main()
