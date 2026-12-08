# Reproduce the offline checks

Python: install root requirements.txt in a virtual environment, run `python rebuild.py`, then `python validate_portfolio.py`. Each reports failures and exits nonzero. The data build updates the current data checks; the extended validator independently reads source/model data.

Optional Node tools: in shared, run `npm install`, then `node validate_m.cjs`. This parses21 M scripts; it does not run queries. For PBIR use the installed `powerbi-report-author validate REPORT_PATH --format json` command, where REPORT_PATH is a project's Report.Report folder. Run `--help` if the installed CLI differs; preserve the returned validator output. The delivered pbir_cli.json files are the actual 0.5.0 results.

Optional Microsoft TOM/TMDL: install .NET8SDK, then use `dotnet run --project shared/TmdlCheck -- PROJECT/Model.SemanticModel/definition` (one or more folder arguments). The package reference is pinned in the supplied csproj. This deserializes TMDL, verifies relationship bindings and round-trips metadata to TMSL. It is not a server process, DAX engine evaluation or imported-data validation. Preserve the JSON stdout as a new validation record, rather than claiming the earlier record covers your edits.

After regenerating code or editing report/model definitions, rerun relevant validators and complete native Desktop checks. SQL parser success does not prove query plans, BigQuery-specific runtime typing/IAM or correct cloud result sets.
