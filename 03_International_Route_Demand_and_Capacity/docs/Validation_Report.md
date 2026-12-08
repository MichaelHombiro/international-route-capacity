# Validation — Project 3

See shared/Validation_and_Acceptance.md for the full execution boundary. Filter shared/data_validation.csv and shared/extended_validation.csv to project=3 for this project's checks. All recorded checks passed. PBIR and TMDL were parsed offline; the supplied model_roundtrip.bim is a metadata serialization check, not a PBIX or imported cache.

Power BI Desktop is unavailable in this Linux build environment. These are complete editable PBIP/PBIR/TMDL fallback packages, with source data and Import-mode queries. There is no native PBIX and no imported VertiPaq cache. Desktop must open the project, evaluate M and DAX, import the supplied CSV tables, render the visuals and save a genuine PBIX. The fallback has passed offline structural and data checks; it has not passed Desktop acceptance.

BigQuery scripts were parsed locally, not dry-run or executed in Google Cloud. The Alteryx workflow is an exact implementation guide with an executed Python equivalent; no YXMD is supplied or claimed as tested. No cloud accounts, paid services or production security were configured. No Power BI screenshots or report PDF exports are included because the reports could not be rendered here. The supplied management PDFs are separate analytical documents, generated from verified data, not screenshots or mock-ups of Power BI.

Use Desktop_Acceptance_Checklist.csv to record actual native results. Source facts and calculated findings are in Management_Brief.md and the reconciliation CSVs. Generated-file sizes are in root File_Inventory.csv; no Power BI refresh, open, memory or visual-rendering timings were measured.
