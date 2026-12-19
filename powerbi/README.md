# Power BI report

Open `investment-risk-performance.pbip` in Power BI Desktop.

Set the `FolderPath` parameter to the absolute path of the repository's
`data\powerbi` folder, then refresh once.

Control values after refresh:

- Growth annualised return: 5.60%
- Growth volatility: 14.60%
- Growth Sharpe ratio: 0.31
- Growth maximum drawdown: -27.37%
- Growth tracking error: 5.44%
- Growth beta: 0.78

The report is stored as PBIP/PBIR/TMDL text files. `DimDate` is an
independent calculated calendar, and every CSV query applies explicit types
with the `en-GB` culture. Do not commit `.pbi` folders, `cache.abf` files or
PBIX exports generated locally by Power BI Desktop.
