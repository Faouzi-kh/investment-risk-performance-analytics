import os
from dotenv import load_dotenv
import pandas as pd
import numpy as np
from datetime import date
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus
from risk_engine import calculate_portfolio_metrics

load_dotenv(".env", encoding="utf-8-sig")
calculation_date = date.today()

# ============================================================
# 1. SQL SERVER CONNECTION
# ============================================================

db_driver = os.getenv("DB_DRIVER")
db_server = os.getenv("DB_SERVER")
db_name = os.getenv("DB_NAME")
db_trusted = os.getenv("DB_TRUSTED_CONNECTION", "yes")

if not all([db_driver, db_server, db_name]):
    raise ValueError("Missing SQL Server configuration in .env")

connection_string = (
    f"DRIVER={{{db_driver}}};"
    f"SERVER={db_server};"
    f"DATABASE={db_name};"
    f"Trusted_Connection={db_trusted};"
)

engine = create_engine(
    "mssql+pyodbc:///?odbc_connect=" + quote_plus(connection_string)
)
# ============================================================
# 2. LOAD PRICE HISTORY
# ============================================================

price_query = """
SELECT
    ph.PriceDate,
    i.Symbol,
    i.Currency,
    ph.ClosePrice
FROM dbo.PriceHistory ph
INNER JOIN dbo.Instrument i
    ON ph.InstrumentID = i.InstrumentID
ORDER BY ph.PriceDate, i.Symbol;
"""

prices = pd.read_sql(text(price_query), engine)

price_matrix = prices.pivot(
    index="PriceDate",
    columns="Symbol",
    values="ClosePrice"
)

currency_map = (
    prices[["Symbol", "Currency"]]
    .drop_duplicates()
    .set_index("Symbol")["Currency"]
)


# ============================================================
# 3. LOAD EXCHANGE RATES
# ============================================================

fx_query = """
SELECT
    RateDate,
    CurrencyPair,
    ExchangeRate
FROM dbo.ExchangeRateHistory;
"""

fx_data = pd.read_sql(text(fx_query), engine)

fx_matrix = fx_data.pivot(
    index="RateDate",
    columns="CurrencyPair",
    values="ExchangeRate"
)


# ============================================================
# 4. CONVERT PRICES INTO EUR
# ============================================================

for symbol, currency in currency_map.items():

    if currency == "USD":
        price_matrix[symbol] = (
            price_matrix[symbol] / fx_matrix["EUR/USD"]
        )

    elif currency == "CHF":
        price_matrix[symbol] = (
            price_matrix[symbol] / fx_matrix["EUR/CHF"]
        )


# ============================================================
# 5. CALCULATE DAILY ASSET RETURNS
# ============================================================

asset_returns = price_matrix.pct_change()


# ============================================================
# 6. LOAD PORTFOLIO HOLDINGS AND IDENTIFIERS
# ============================================================

holdings_query = """
SELECT
    p.PortfolioID,
    p.PortfolioName,
    i.Symbol,
    ph.Weight
FROM dbo.PortfolioHolding ph
INNER JOIN dbo.Portfolio p
    ON ph.PortfolioID = p.PortfolioID
INNER JOIN dbo.Instrument i
    ON ph.InstrumentID = i.InstrumentID;
"""

holdings = pd.read_sql(text(holdings_query), engine)

portfolio_ids = (
    holdings[["PortfolioID", "PortfolioName"]]
    .drop_duplicates()
    .set_index("PortfolioName")["PortfolioID"]
    .to_dict()
)


# ============================================================
# 7. CALCULATE PORTFOLIO RETURNS
# ============================================================

portfolio_returns = pd.DataFrame()

for portfolio in holdings["PortfolioName"].unique():

    portfolio_holdings = holdings[
        holdings["PortfolioName"] == portfolio
    ]

    weights = portfolio_holdings.set_index("Symbol")["Weight"]

    selected_returns = asset_returns[weights.index]

    portfolio_returns[portfolio] = (
        selected_returns @ weights
    ).dropna()


# ============================================================
# 8. PORTFOLIO RISK METRICS
# ============================================================

risk_results = []

print("\nPORTFOLIO RISK METRICS")
print("================================")

for portfolio in portfolio_returns.columns:

    metrics = calculate_portfolio_metrics(
        portfolio_returns[portfolio]
    )

    print(f"\n{portfolio}")
    print("--------------------------------")

    for metric, value in metrics.items():
        print(f"{metric}: {value:.4f}")

    risk_results.append({
        "PortfolioID": int(portfolio_ids[portfolio]),
        "CalculationDate": calculation_date,
        "AnnualizedReturn": metrics["Annualized Return"],
        "AnnualizedVolatility": metrics["Annualized Volatility"],
        "VaR95": metrics["VaR 95%"],
        "VaR99": metrics["VaR 99%"],
        "ExpectedShortfall95": metrics["Expected Shortfall 95%"],
        "MaximumDrawdown": metrics["Maximum Drawdown"],
        "SharpeRatio": metrics["Sharpe Ratio"]
    })

risk_df = pd.DataFrame(risk_results)


# ============================================================
# 9. BENCHMARK ANALYSIS
# ============================================================

benchmark_returns = asset_returns["MSCIWORLD"].dropna()

benchmark_results = []

print("\nBENCHMARK ANALYSIS - MSCI WORLD")
print("================================")

for portfolio in portfolio_returns.columns:

    comparison = pd.concat(
        [
            portfolio_returns[portfolio].rename("Portfolio"),
            benchmark_returns.rename("Benchmark")
        ],
        axis=1
    ).dropna()

    active_returns = (
        comparison["Portfolio"] - comparison["Benchmark"]
    )

    tracking_error = active_returns.std() * np.sqrt(252)

    annualized_active_return = active_returns.mean() * 252

    information_ratio = (
        annualized_active_return / tracking_error
        if tracking_error != 0 else np.nan
    )

    beta = (
        comparison["Portfolio"].cov(comparison["Benchmark"])
        / comparison["Benchmark"].var()
    )

    print(f"\n{portfolio}")
    print("--------------------------------")
    print(f"Tracking Error: {tracking_error:.4f}")
    print(f"Annualized Active Return: {annualized_active_return:.4f}")
    print(f"Information Ratio: {information_ratio:.4f}")
    print(f"Beta: {beta:.4f}")

    benchmark_results.append({
        "PortfolioID": int(portfolio_ids[portfolio]),
        "CalculationDate": calculation_date,
        "TrackingError": tracking_error,
        "AnnualizedActiveReturn": annualized_active_return,
        "InformationRatio": information_ratio,
        "Beta": beta
    })

benchmark_metrics_df = pd.DataFrame(benchmark_results)


# ============================================================
# 10. PREPARE DAILY RETURNS FOR SQL
# ============================================================

daily_return_rows = []

for portfolio in portfolio_returns.columns:

    series = portfolio_returns[portfolio].dropna()

    for return_date, daily_return in series.items():

        daily_return_rows.append({
            "PortfolioID": int(portfolio_ids[portfolio]),
            "ReturnDate": pd.Timestamp(return_date).date(),
            "DailyReturn": float(daily_return)
        })

portfolio_daily_df = pd.DataFrame(daily_return_rows)


benchmark_daily_df = pd.DataFrame({
    "BenchmarkSymbol": "MSCIWORLD",
    "ReturnDate": [
        pd.Timestamp(d).date()
        for d in benchmark_returns.index
    ],
    "DailyReturn": benchmark_returns.values
})


# ============================================================
# 11. SAVE RESULTS INTO SQL SERVER
# ============================================================

print("\nSAVING RESULTS TO SQL SERVER")
print("================================")

with engine.begin() as connection:

    # Replace previous calculated results
    connection.execute(
        text("DELETE FROM dbo.PortfolioDailyReturns")
    )

    connection.execute(
        text("DELETE FROM dbo.BenchmarkDailyReturns")
    )

    connection.execute(
        text("DELETE FROM dbo.PortfolioRiskMetrics")
    )

    connection.execute(
        text("DELETE FROM dbo.PortfolioBenchmarkMetrics")
    )

    # Insert daily portfolio returns
    portfolio_daily_df.to_sql(
        "PortfolioDailyReturns",
        con=connection,
        schema="dbo",
        if_exists="append",
        index=False
    )

    # Insert daily benchmark returns
    benchmark_daily_df.to_sql(
        "BenchmarkDailyReturns",
        con=connection,
        schema="dbo",
        if_exists="append",
        index=False
    )

    # Insert portfolio risk metrics
    risk_df.to_sql(
        "PortfolioRiskMetrics",
        con=connection,
        schema="dbo",
        if_exists="append",
        index=False
    )

    # Insert benchmark comparison metrics
    benchmark_metrics_df.to_sql(
        "PortfolioBenchmarkMetrics",
        con=connection,
        schema="dbo",
        if_exists="append",
        index=False
    )


print("\nSQL STORAGE COMPLETED")
print("--------------------------------")
print("Portfolio daily returns:", len(portfolio_daily_df))
print("Benchmark daily returns:", len(benchmark_daily_df))
print("Portfolio risk records:", len(risk_df))
print("Benchmark metric records:", len(benchmark_metrics_df))


# ============================================================
# 12. BENCHMARK STANDALONE PERFORMANCE
# ============================================================

print("\nMSCI WORLD - EUR PERFORMANCE")
print("================================")

print(
    "Annualized arithmetic return:",
    round(benchmark_returns.mean() * 252, 4)
)

print(
    "Annualized volatility:",
    round(benchmark_returns.std() * np.sqrt(252), 4)
)

print(
    "Total cumulative return:",
    round((1 + benchmark_returns).prod() - 1, 4)
)

engine.dispose()
