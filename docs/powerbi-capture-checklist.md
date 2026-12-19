# Power BI recapture note

The images in `docs/images/` are real Power BI Desktop captures of the
four report pages, refreshed from the simulated data in this repository.
Use this note only when the data or report design changes and the captures
need to be retaken.

## Before capturing

1. Open `powerbi/investment-risk-performance.pbip` in Power BI Desktop.
2. Set `FolderPath` to the absolute path of `data\powerbi` in your local
   clone. Do not commit that personal path.
3. Refresh once and wait for every query to finish.
4. Confirm there is no circular-reference error and no visual error.
5. Check these control values:
   - Growth annualised return: 5.60%
   - Growth volatility: 14.60%
   - Growth Sharpe ratio: 0.31
   - Growth maximum drawdown: -27.37%
   - Growth tracking error: 5.44%
   - Growth beta: 0.78
6. Click each sidebar item and confirm page navigation works.
7. Confirm percentages use a decimal point and dates/months are in English.

## Captures

Capture only the report canvas, without the Power BI ribbon, page tabs,
taskbar, personal folders or notifications.

| Page | Filename |
|---|---|
| 1. Overview | `docs/images/01_overview.png` |
| 2. Performance | `docs/images/02_performance.png` |
| 3. Risk Analysis | `docs/images/03_risk_analysis.png` |
| 4. Benchmark Comparison | `docs/images/04_benchmark_comparison.png` |

Check that KPI values, axis labels, legends and table headers are not
truncated and that navigation labels are fully visible. Keep the
simulated-data disclaimer in the README.

## After capturing

Run `git status` and confirm no `.pbi` folder, `cache.abf`, PBIX export,
personal path or credential is staged.
