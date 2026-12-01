
import pandas as pd
import numpy as np
import os
from dotenv import load_dotenv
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
# 2. Vérifier que la table ne contient pas déjà des données
with engine.connect() as conn:
    count = conn.execute(
        text("SELECT COUNT(*) FROM dbo.ExchangeRateHistory")
    ).scalar()

if count > 0:
    print(f"La table contient déjà {count} lignes.")
    print("Aucune donnée n'a été ajoutée pour éviter les doublons.")
    raise SystemExit

# 3. Générer les dates
dates = pd.bdate_range(
    start="2021-01-01",
    end="2025-12-31"
)

np.random.seed(123)

# 4. Générer les taux de change synthétiques
def generate_fx_rates(start_rate, daily_volatility):
    daily_returns = np.random.normal(
        loc=0.0,
        scale=daily_volatility,
        size=len(dates)
    )
    return start_rate * np.exp(np.cumsum(daily_returns))

eur_usd = generate_fx_rates(1.20, 0.004)
eur_chf = generate_fx_rates(1.08, 0.003)

# 5. Construire le DataFrame
fx_data = pd.concat([
    pd.DataFrame({
        "CurrencyPair": "EUR/USD",
        "RateDate": dates,
        "ExchangeRate": eur_usd
    }),
    pd.DataFrame({
        "CurrencyPair": "EUR/CHF",
        "RateDate": dates,
        "ExchangeRate": eur_chf
    })
], ignore_index=True)

# 6. Insérer les données dans SQL Server
fx_data.to_sql(
    name="ExchangeRateHistory",
    con=engine,
    schema="dbo",
    if_exists="append",
    index=False,
    chunksize=1000
)

print("Génération terminée.")
print(f"Nombre de taux insérés : {len(fx_data)}")
print(f"Période : {dates.min().date()} au {dates.max().date()}")
print(f"Nombre de dates : {len(dates)}")
