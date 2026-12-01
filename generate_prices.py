
import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus

# --------------------------------------------------
# 1. SQL SERVER CONNECTION
# --------------------------------------------------

import os
from dotenv import load_dotenv

load_dotenv(".env", encoding="utf-8-sig")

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
    "mssql+pyodbc:///?odbc_connect=" +
    quote_plus(connection_string)
)

# --------------------------------------------------
# 2. LOAD FINANCIAL INSTRUMENTS
# --------------------------------------------------

query = """
SELECT InstrumentID, Symbol, InstrumentType, Currency
FROM dbo.Instrument
"""

instruments = pd.read_sql(query, engine)

# --------------------------------------------------
# 3. GENERATE COMMON MARKET FACTORS
# --------------------------------------------------

dates = pd.bdate_range(
    start="2021-01-01",
    end="2025-12-31"
)

np.random.seed(42)

n = len(dates)

# Global equity market factor
market_mean = 0.07 / 252
market_vol = 0.16 / np.sqrt(252)

market_factor = np.random.normal(
    market_mean,
    market_vol,
    n
)

# Independent bond factor
bond_mean = 0.025 / 252
bond_vol = 0.045 / np.sqrt(252)

bond_factor = np.random.normal(
    bond_mean,
    bond_vol,
    n
)

# --------------------------------------------------
# 4. GENERATE CORRELATED INSTRUMENT RETURNS
# --------------------------------------------------

all_prices = []

for _, instrument in instruments.iterrows():

    symbol = instrument["Symbol"]
    instrument_type = str(
        instrument["InstrumentType"]
    ).lower()

    # Default assumptions
    annual_return = 0.07
    annual_volatility = 0.18
    beta = 1.0
    factor = market_factor

    # Global benchmark
    if symbol == "MSCIWORLD":

        returns = market_factor.copy()

    # Regional equity benchmarks
    elif symbol == "SP500":

        beta = 1.05
        annual_return = 0.08
        annual_volatility = 0.18
        factor = market_factor

    elif symbol == "STOXX600":

        beta = 0.95
        annual_return = 0.07
        annual_volatility = 0.19
        factor = market_factor

    # Individual equities
    elif instrument_type == "equity":

        beta = 1.0
        annual_return = 0.08
        annual_volatility = 0.22
        factor = market_factor

    # Bonds and fixed income
    elif instrument_type in ["bond", "fixed income"]:

        beta = -0.10
        annual_return = 0.025
        annual_volatility = 0.06
        factor = market_factor

    # Bond ETF
    elif symbol == "AGG":

        beta = -0.10
        annual_return = 0.03
        annual_volatility = 0.06
        factor = market_factor

    # Equity ETF
    elif symbol == "SPY":

        beta = 1.0
        annual_return = 0.08
        annual_volatility = 0.18
        factor = market_factor

    # Remaining instruments
    else:

        beta = 0.0
        annual_return = 0.06
        annual_volatility = 0.14
        factor = bond_factor

    # Benchmark instruments other than MSCI World
    if symbol in ["SP500", "STOXX600"]:
        idiosyncratic_vol = np.sqrt(
            max(
                annual_volatility**2
                - (beta * 0.16)**2,
                0
            )
        ) / np.sqrt(252)

        returns = (
            annual_return / 252
            + beta * (market_factor - market_mean)
            + np.random.normal(
                0,
                idiosyncratic_vol,
                n
            )
        )

    elif symbol != "MSCIWORLD":

        factor_vol_annual = 0.16 if factor is market_factor else 0.045

        idiosyncratic_vol = np.sqrt(
            max(
                annual_volatility**2
                - (beta * factor_vol_annual)**2,
                0
            )
        ) / np.sqrt(252)

        factor_mean = (
            market_mean
            if factor is market_factor
            else bond_mean
        )

        returns = (
            annual_return / 252
            + beta * (factor - factor_mean)
            + np.random.normal(
                0,
                idiosyncratic_vol,
                n
            )
        )

    # Prevent mathematically invalid prices
    returns = np.maximum(returns, -0.99)

    prices = 100 * np.cumprod(1 + returns)

    instrument_prices = pd.DataFrame({
        "InstrumentID": instrument["InstrumentID"],
        "PriceDate": dates,
        "ClosePrice": prices
    })

    all_prices.append(instrument_prices)

# --------------------------------------------------
# 5. COMBINE PRICE SERIES
# --------------------------------------------------

price_history = pd.concat(
    all_prices,
    ignore_index=True
)

price_history["PriceDate"] = (
    price_history["PriceDate"].dt.date
)

price_history["ClosePrice"] = (
    price_history["ClosePrice"].round(6)
)

# --------------------------------------------------
# 6. REPLACE OLD DATA IN SQL SERVER
# --------------------------------------------------

with engine.begin() as conn:

    conn.execute(
        text("DELETE FROM dbo.PriceHistory")
    )

    price_history.to_sql(
        "PriceHistory",
        conn,
        schema="dbo",
        if_exists="append",
        index=False,
        chunksize=5000
    )

# --------------------------------------------------
# 7. CONFIRMATION
# --------------------------------------------------

print("CORRELATED PRICE HISTORY GENERATED")
print("-----------------------------------")
print("Number of instruments:", len(instruments))
print("Number of price records:", len(price_history))
print("First date:", price_history["PriceDate"].min())
print("Last date:", price_history["PriceDate"].max())
print("Data successfully replaced in SQL Server.")
