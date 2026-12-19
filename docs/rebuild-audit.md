# Rebuild audit — Investment Risk & Performance Analytics

## Scope and inspection limits

The public repository was reviewed from its README, Python code, tests,
requirements, mockup screenshots and file inventory. The original SQL file
was not decoded in full because it was not UTF-8 text in the reviewed copy,
and the original `Graph.pbix` binary was not extracted or executed. The
rebuild therefore does not copy original files; it reconstructs the project
from the documented intent and the readable code.

No original code was executed. Nothing was published or pushed during the
rebuild.

## Major problems found

1. **The demonstration required SQL Server.** Data generation, analysis and
   Power BI refresh depended on SQL Server, SSMS, ODBC, a manually created
   database, a `.env` file and a PBIX connection reconfiguration.
2. **The documented Python command was inconsistent with the imports.**
   `python -m src.portfolio_analysis` did not match the top-level
   `risk_engine` import and missing package structure.
3. **The observation count was ambiguous.** Prices from 2021 to 2025 produced
   one fewer return than the number of price dates because there was no
   explicit 31 December 2020 base date.
4. **The benchmark was insufficiently labelled.** The symbol `MSCIWORLD`
   could be read as the real index even though the data were synthetic.
5. **Return conventions were mixed without explanation.** Annualised return
   was geometric, active return was arithmetic and the standalone benchmark
   display used another arithmetic convention.
6. **Weights and alignment were not validated.** The analysis did not prove
   that target weights summed to 100%, that symbols matched, or that every
   strategy used the same return dates.
7. **Generation was fragile.** Instrument order came from the database,
   some instrument branches could be unreachable depending on type, FX
   regeneration behaved differently from price regeneration, and results
   were deleted and rewritten with the execution date.
8. **Power BI was opaque.** The repository contained a PBIX binary and
   mockup screenshots rather than reviewable report definitions, typed
   exports or real captures.
9. **Dependencies were heavier than needed.** SciPy and Matplotlib were
   listed but not used in the readable code; several text files carried a
   BOM and the SQL file was not UTF-8.
10. **Benchmark mismatch was not prominent enough.** Comparing Conservative
    and Balanced strategies with a 100% equity benchmark mechanically
    produced large negative active returns and tracking errors.

## Corrections applied

- Rebuilt the pipeline in Python standard library only; no SQL Server,
  network, Pandas, NumPy, SciPy, SQLAlchemy, pyodbc or dotenv is required.
- Added an explicit 31 December 2020 base date and exactly 1,304 daily
  returns for 2021–2025.
- Renamed instruments with `SIM_` symbols and “(simulated)” display names;
  the benchmark is `SIM_MSCI_WORLD` / “MSCI World (simulated)”.
- Validated target weights, common dates, positive prices/FX and metric
  inputs.
- Documented FX quotation and conversion, geometric annualisation,
  arithmetic active return, geometric return difference, VaR/ES quantile
  convention, Sharpe conversion and capture definitions.
- Added full-sample shock calibration so the seeded demonstration matches
  its documented factor assumptions instead of depending on seed luck.
- Generated CSV exports plus a manifest with seed, counts and SHA-256
  hashes.
- Rebuilt Power BI as PBIP/PBIR/TMDL text with four English pages, labelled
  sidebar navigation, 3840×2160 backgrounds, native transparent visuals,
  `en-GB` formats, explicit Power Query types and an independent `DimDate`.
- Kept SQL Server as an optional, documented UTF-8 schema/check layer.
- Replaced the original mockups with real Power BI Desktop captures of the
  four report pages, refreshed from the simulated data, plus a recapture
  note for future design or data changes.
- Added a professional English README with exact results, methodology,
  limitations, confidentiality and an all-rights-reserved licence statement.

## Verified results

- Conservative: 3.46% annualised return, 4.72% volatility, Sharpe 0.32,
  maximum drawdown -7.86%.
- Balanced: 4.60% annualised return, 8.97% volatility, Sharpe 0.33,
  maximum drawdown -17.14%.
- Growth: 5.60% annualised return, 14.60% volatility, Sharpe 0.31,
  maximum drawdown -27.37%.
- MSCI World (simulated): 5.36% annualised return, 18.16% volatility,
  Sharpe 0.27, maximum drawdown -36.37%.
- Growth tracking error: 5.44%; arithmetic active return: -0.35%;
  geometric return difference: +0.24%; information ratio: -0.07; beta: 0.78.

## Validation performed

- Python unit and pipeline tests pass.
- Microsoft PBIR validator: 0 errors, 0 warnings.
- Visual reference check: every measure and column referenced by the report
  exists in the semantic model.
- Dependency check: CSV tables depend only on `FolderPath`; `DimDate` and
  `_Measures` are independent, so there is no DimDate circular reference.
- Final package audit checks for secrets, e-mail addresses, personal paths,
  caches, `.env` files, PBIX binaries and unexpected heavy data.

## Honest limitations

- The four README images are real Power BI Desktop captures validated
  against the control values. If the data or design changes, the report
  must be refreshed and the pages recaptured before the images are updated.
- The optional SQL Server scripts were not executed against a live SQL
  Server instance.
- All results come from calibrated simulated data. They demonstrate method
  and implementation, not market performance.
