# Investment Risk & Performance Analytics Platform

## 1. Project Overview

A multi-asset investment risk and performance analytics platform designed to assess portfolio performance, measure market risk and compare investment strategies against a global equity benchmark.

The project combines Python-based financial calculations, SQL Server data storage and Power BI visualisation to demonstrate an end-to-end analytical workflow.

It is a portfolio project developed for demonstration and learning purposes. It is not a production banking risk system.

## 2. Key Objectives

- Build and manage a financial dataset using SQL Server.
- Generate and process multi-asset price and foreign exchange data.
- Calculate portfolio returns and investment risk indicators using Python.
- Compare portfolio performance against the MSCI World benchmark.
- Store analytical results in a relational database.
- Present results through an interactive Power BI dashboard.
- Validate core financial calculations with automated unit tests.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Financial calculations and data processing |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical calculations |
| SciPy | Scientific computing |
| SQL Server | Financial data storage |
| SQLAlchemy | Database connectivity |
| pyodbc | SQL Server connection |
| Power BI | Interactive reporting and visualisation |
| Git / GitHub | Version control and project sharing |

## 4. Risk & Performance Metrics

The analytical engine calculates the following indicators:

**Portfolio performance**
- Annualised return
- Daily returns
- Cumulative performance

**Market risk**
- Annualised volatility
- Historical Value at Risk (VaR) at 95% and 99%
- Expected Shortfall at 95%
- Maximum Drawdown

**Risk-adjusted performance**
- Sharpe Ratio

**Benchmark analysis**
- Tracking Error
- Active Return
- Information Ratio
- Beta

## 5. Technical Architecture

The project follows a three-layer architecture.

### Data Layer
SQL Server stores:
- Asset classes and financial instruments
- Portfolio definitions and holdings
- Historical instrument prices
- Foreign exchange rates
- Portfolio daily returns
- Benchmark returns
- Portfolio risk and benchmark metrics

### Processing Layer
Python scripts handle:
- Synthetic financial data generation
- Foreign exchange conversion
- Portfolio return calculations
- Risk and performance measurements
- SQL Server data integration

### Reporting Layer
Power BI provides interactive dashboards for:
- Overall portfolio performance
- Risk analysis
- Portfolio versus benchmark comparison

### Data Flow

1. Synthetic market data is generated using Python.
2. Price and FX data are stored in SQL Server.
3. Python retrieves the relevant data and calculates portfolio analytics.
4. Results are written back to SQL Server.
5. Power BI connects to SQL Server to visualise the results.

## 6. Data & Methodology

### Dataset

The project uses synthetic financial data covering January 2021 to December 2025.

The dataset includes:
- 15 financial instruments
- 3 investment portfolios
- 1,304 business-day observations
- Historical prices and foreign exchange rates

### Portfolio Strategies

Three investment strategies are modelled:

- Conservative Portfolio
- Balanced Portfolio
- Growth Portfolio

Each portfolio uses predefined asset weights, with a constant-mix assumption.

### Benchmark

The portfolios are compared against the MSCI World benchmark.

### Methodological Assumptions

- 252 trading days per year for annualisation.
- Annual risk-free rate of 2% for Sharpe Ratio calculations.
- Historical VaR and Expected Shortfall calculations.
- Synthetic market data generated using a factor-based model.
- Portfolio weights remain constant throughout the simulation.

### Limitations

This project uses synthetic data, not actual market observations.

The model does not incorporate transaction costs, taxes, market liquidity constraints or actual exchange holiday calendars.

Results are illustrative and should not be interpreted as actual investment performance or forecasts.

## 7. Installation & Execution

### Prerequisites

- Python 3.14 or compatible version
- Microsoft SQL Server
- SQL Server Management Studio (SSMS)
- ODBC Driver 17 for SQL Server
- Power BI Desktop

### Clone the Repository

```bash
git clone https://github.com/Faouzi-kh/investment-risk-performance-analytics.git
cd investment-risk-performance-analytics
```

### Create a Virtual Environment

```bash
python -m venv .venv
.venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure SQL Server Connection

Create a local `.env` file in the project root using `.env.example` as a template.

Update the connection settings:

```text
DB_DRIVER=ODBC Driver 17 for SQL Server
DB_SERVER=YOUR_SQL_SERVER
DB_NAME=InvestmentRiskDB
DB_TRUSTED_CONNECTION=yes
```

### Create the Database

Create the `InvestmentRiskDB` database in SQL Server.

Execute the SQL script:

```text
sql/01_create_database_schema.sql
```

### Generate Synthetic Data

Run the following scripts:

```bash
python generate_fx.py
python generate_prices.py
```

### Run Portfolio Analytics

```bash
python -m src.portfolio_analysis
```

### Run Unit Tests

```bash
python -m unittest discover -s tests -v
```

### Open the Power BI Dashboard

Open `Graph.pbix` using Power BI Desktop.

Configure the SQL Server connection for your local environment if required.

## 8. Project Structure

```text
investment-risk-performance-analytics/
│
├── src/
│   ├── portfolio_analysis.py
│   └── risk_engine.py
│
├── sql/
│   └── 01_create_database_schema.sql
│
├── tests/
│   └── test_risk_engine.py
│
├── screenshots/
│   ├── 01_overview_mockup.png
│   ├── 02_risk_analysis_mockup.png
│   └── 03_benchmark_comparison_mockup.png
│
├── generate_fx.py
├── generate_prices.py
├── requirements.txt
├── .env.example
├── .gitignore
├── Graph.pbix
└── README.md
```

## 9. Project Status

The current prototype includes:

- SQL Server database schema and data storage.
- Synthetic financial price and FX data generation.
- Python portfolio performance and risk calculations.
- Benchmark comparison metrics.
- SQL Server integration.
- Interactive Power BI reporting.
- Automated unit tests for the risk engine.

The project demonstrates an end-to-end financial analytics workflow using Python, SQL Server and Power BI.

## 10. Dashboard Mockups

The following images are illustrative design mockups showing possible dashboard layouts. They are not screenshots of the actual Power BI report.

### Overview

![Overview](screenshots/01_overview_mockup.png)

### Risk Analysis

![Risk Analysis](screenshots/02_risk_analysis_mockup.png)

### Benchmark Comparison

![Benchmark Comparison](screenshots/03_benchmark_comparison_mockup.png)
