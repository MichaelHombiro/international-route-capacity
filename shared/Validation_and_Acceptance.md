# What was tested

Snapshot: 7 December 2026. Local Python/DuckDB processing was executed. The recorded data build took 31.8 seconds and the extended validation took 12.04 seconds in this build environment; these are single observed runs, not laptop, Desktop or cloud benchmarks.

| Check group | Evidence | Result / boundary |
| --- | --- | --- |
| Preparation and independent raw reconciliations | data_validation.csv | 47 checks passed; 0 failed |
| Relationships, bounds, field references, relocation, filtered totals and SQL parser | extended_validation.csv | 57 checks passed; 0 failed |
| TMDL metadata | tmdl_validation.json and per-project model_roundtrip.bim | All 3 parsed/round-tripped with Microsoft TOM/TMDL; no engine execution |
| PBIR | per-project pbir_cli.json | All 3 passed Microsoft report-authoring CLI, 0 errors and 0 warnings |
| Power Query | m_syntax_validation.json | 21 query scripts passed Microsoft syntax parser; no M evaluation |
| GoogleSQL | extended_validation.csv | 15 files parsed locally; no BigQuery dry run or jobs |
| Report rendering / saved PBIX | Desktop checklist | Not executed; native PBIX not created |

The 104 data/static checks include source-to-model headline reconciliations, unique/present keys, relationship cardinality/foreign keys, valid survey weights/scales, flight denominators and scope, 36-month traffic coverage, weighted-capacity ratios and reproducible filters. The extended survey check compares all 25 questions across 7 boarding areas (175 groups). Other checks compare monthly/origin flight metrics and carrier-month traffic totals against independent source calculations. Grand-total arithmetic was checked locally; DAX filter context and native visual interactions still require Desktop.

The relocation check copied actual CSV/Parquet model files to a temporary root and resolved/read every M-referenced CSV path there. It did not evaluate Power Query or perform a Desktop refresh. Source hash verification and final packaging integrity are recorded separately in Delivery_Validation.json.

## Known source observations, not hidden failures

- Survey: 184 respondents lack a valid overall rating. Valid n differs by question. 25 unpivoted answers per respondent are not 25 passengers. INTDATE is a day number; the full interview dates were not established, so only year 2018 is reported.
- Flights: 7,600 blank arrival delays, including 6,400 cancellations and 1,199 diversions; one additional non-cancelled/non-diverted record has missing arrival delay and is excluded from the eligible denominator. Source cause totals match reported arrival delay for eligible late flights. No scheduled 2400 records occur in the scoped data; the normalization rule handles 2400 as minute 0 with a +1 day offset, without claiming an observed 2400 case.
- Traffic: 87,163 raw records fall outside class F and configuration 1/3; these exclusions are listed by class/configuration. There are 246 retained zero-seat records; they are preserved and surfaced, and no negative counts or passengers-above-seats rows were found in scope. No fabricated demand is added to fill coverage.

## Outstanding acceptance

Power BI Desktop is unavailable in this Linux build environment. These are complete editable PBIP/PBIR/TMDL fallback packages, with source data and Import-mode queries. There is no native PBIX and no imported VertiPaq cache. Desktop must open the project, evaluate M and DAX, import the supplied CSV tables, render the visuals and save a genuine PBIX. The fallback has passed offline structural and data checks; it has not passed Desktop acceptance.

BigQuery scripts were parsed locally, not dry-run or executed in Google Cloud. The Alteryx workflow is an exact implementation guide with an executed Python equivalent; no YXMD is supplied or claimed as tested. No cloud accounts, paid services or production security were configured. No Power BI screenshots or report PDF exports are included because the reports could not be rendered here. The supplied management PDFs are separate analytical documents, generated from verified data, not screenshots or mock-ups of Power BI.

Use the per-project `validation/Desktop_Acceptance_Checklist.csv`, keep evidence and replace PENDING only after performing the check. Suggested record fields are tester, date, Desktop version, actual result, evidence path and comments. Native report errors must be resolved before representing these as working PBIX deliverables. The package provides exact editable metadata and data to make that validation concrete.
