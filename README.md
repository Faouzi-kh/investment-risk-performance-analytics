# Investment Risk & Performance Analytics Platform



## 1. Project Overview



A multi-asset investment risk and performance analytics platform designed to assess portfolio performance, measure market risk and compare investment strategies against a global equity benchmark.



The project combines Python-based financial calculations, SQL Server data storage and Power BI visualisation to deliver an end-to-end analytical workflow.



Developed as a practical demonstration of investment risk management, portfolio analytics, financial data processing and business intelligence capabilities.



## 2. Key Objectives



\- Analyse the risk and performance of multi-asset investment portfolios.

\- Calculate key portfolio risk indicators using Python.

\- Compare portfolio performance against the MSCI World benchmark.

\- Store and structure financial data and analytical outputs in SQL Server.

\- Deliver interactive dashboards through Power BI.

\- Demonstrate an integrated workflow from financial data processing to investment reporting.



## 3. Technology Stack



\- \*\*Python:\*\* Financial calculations, portfolio analytics and data processing.

\- \*\*SQL Server:\*\* Relational database and financial data storage.

\- \*\*Power BI:\*\* Interactive dashboards and performance visualisation.

\- \*\*Pandas / NumPy:\*\* Data manipulation and numerical calculations.

\- \*\*SQLAlchemy / pyodbc:\*\* Python-to-SQL Server connectivity.



## 4. Risk & Performance Metrics



| Category | Metrics |

|---|---|

| Returns | Annualised Return, Daily Returns, Cumulative Return |

| Market Risk | Annualised Volatility, Historical VaR (95% and 99%), Expected Shortfall (95%) |

| Downside Risk | Maximum Drawdown |

| Risk-Adjusted Performance | Sharpe Ratio |

| Benchmark Analysis | Tracking Error, Annualised Active Return, Information Ratio, Beta |



All portfolio returns and risk calculations are expressed in EUR. Portfolio performance is compared against the MSCI World benchmark.



## 5. Technical Architecture



The platform follows a three-layer architecture.



### Data Layer – SQL Server

\- Stores instrument reference data, portfolio holdings, historical prices and exchange rates.

\- Stores calculated portfolio returns, risk metrics and benchmark comparison results.



### Calculation Layer – Python

\- Retrieves financial data from SQL Server.

\- Converts instrument prices into EUR.

\- Calculates portfolio returns and risk indicators.

\- Persists analytical results back into SQL Server.



### Visualisation Layer – Power BI

\- Connects to SQL Server.

\- Presents portfolio performance and risk indicators.

\- Provides interactive portfolio selection and benchmark comparisons.



### Data Flow



SQL Server → Python Analytics Engine → SQL Server → Power BI Dashboard



## 6. Data & Methodology



### Data Sources



This project uses synthetically generated financial data for demonstration and testing purposes.



The dataset covers January 2021 to December 2025 and includes:



\- Equity instruments

\- Fixed-income instruments

\- Exchange-traded funds (ETFs)

\- Global equity benchmarks

\- EUR/USD and EUR/CHF exchange rates



The dataset is not intended to represent actual historical market prices or investment performance.



### Portfolio Construction



Three model portfolios are included:



\- Conservative Portfolio

\- Balanced Portfolio

\- Growth Portfolio



Each portfolio uses predefined asset allocations and is compared against the MSCI World benchmark.



Portfolio weights are held constant throughout the simulation, implying daily constant-mix rebalancing.



### Calculation Assumptions



\- 252 trading days per year for annualisation.

\- A 2% annual risk-free rate for the Sharpe Ratio.

\- Historical one-day Value at Risk and Expected Shortfall.

\- Portfolio returns calculated in EUR.

\- USD and CHF instruments converted using simulated EUR/USD and EUR/CHF exchange rates.

\- Risk metrics calculated from daily portfolio returns.



### Limitations



This is a prototype analytics platform, not a production-grade risk management system.



Its results depend on synthetic market data and simplified modelling assumptions. The model does not incorporate actual exchange calendars, transaction costs, liquidity constraints, taxes, bond coupon accruals or dynamic portfolio rebalancing decisions.



## 7. Installation & Execution



### Prerequisites



\- Windows environment

\- Python 3.14 or compatible version

\- Microsoft SQL Server

\- SQL Server Management Studio (SSMS)

\- Microsoft ODBC Driver 17 for SQL Server

\- Power BI Desktop



### 1. Clone the Repository



```bash

git clone https://github.com/YOUR\_USERNAME/InvestmentRiskPlatform.git

cd InvestmentRiskPlatform

```



### 2. Install Python Dependencies



Create and activate a virtual environment:



```bash

python -m venv .venv

.venv\\Scripts\\activate

```



Install the required packages:



```bash

pip install -r requirements.txt

```



### 3. Configure the Database Connection



Create a local `.env` file based on `.env.example`.



Update the SQL Server connection settings:



```text

DB\_DRIVER=ODBC Driver 17 for SQL Server

DB\_SERVER=YOUR\_SQL\_SERVER

DB\_NAME=InvestmentRiskDB

DB\_TRUSTED\_CONNECTION=yes

```



The `.env` file is excluded from version control.



### 4. Create and Populate the Database



\- Create the `InvestmentRiskDB` database in SQL Server.

\- Execute `sql/01\_create\_database\_schema.sql` to create the database tables.

\- Run `generate\_fx.py` to generate synthetic exchange-rate data.

\- Run `generate\_prices.py` to generate synthetic instrument prices.



### 5. Run the Portfolio Analytics Engine



Execute:



```bash

python src/portfolio\_analysis.py

```



The script calculates portfolio returns, risk metrics and benchmark comparison indicators, then stores the results in SQL Server.



### 6. Run Unit Tests



Execute:



```bash

python -m unittest discover -s tests -v

```



### 7. Open the Power BI Dashboard



Open `Graph.pbix` using Power BI Desktop and configure the SQL Server connection to your local database.



Refresh the data to display the latest analytical results.



## 8. Project Structure



```text

InvestmentRiskPlatform/

│

├── sql/

│   └── 01\_create\_database\_schema.sql

│

├── src/

│   ├── portfolio\_analysis.py

│   └── risk\_engine.py

│

├── tests/

│   └── test\_risk\_engine.py

│

├── generate\_fx.py

├── generate\_prices.py

├── Graph.pbix

├── requirements.txt

├── .env.example

├── .gitignore

└── README.md

```



## 9. Project Status



The prototype includes:



\- Synthetic financial data generation.

\- SQL Server database integration.

\- Python portfolio risk and performance calculations.

\- Automated storage of analytical results.

\- Interactive Power BI dashboards.

\- Unit tests for the risk calculation engine.



## 10. Dashboard Mockups

The following images illustrate the intended visual presentation of the project's analytical capabilities. They are illustrative mockups, not screenshots of the actual Power BI report.

### Overview
![Overview](screenshots/01_overview_mockup.png)

### Risk Analysis
![Risk Analysis](screenshots/02_risk_analysis_mockup.png)

### Benchmark Comparison
![Benchmark Comparison](screenshots/03_benchmark_comparison_mockup.png)

