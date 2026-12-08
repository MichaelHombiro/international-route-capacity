# Open, validate and save genuine PBIX files

## Prerequisites and exact path

Use a current standard 64-bit Power BI Desktop build for Windows, not Power BI Report Server Desktop. PBIP and PBIR capabilities can depend on version and preview settings. Record the actual installed version from Help > About. Microsoft reference: https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview and https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report.

Download the repository and run `python prepare_data.py` from its root to verify and extract the data release. If working offline, use `python prepare_data.py --archive PATH_TO_DATA_ZIP`. Extract the whole ZIP; do not open a PBIP from inside an archive or move the PBIP away from its report/model siblings. A short folder such as `C:\AP` avoids Windows path-length problems. If extraction adds another enclosing folder, DataRoot must be the inner folder that directly contains this repository’s numbered project folder. Each repository contains one independent model.

## Open and refresh each project

1. With Desktop closed, optionally run `python configure_DataRoot.py` from the extracted root. This writes the current root into this project’s model parameter. It requires Python but no additional packages. Alternatively configure the parameter manually in step 4.
2. Double-click the chosen project's `.pbip`. If the installed release requires them, enable the Power BI Project/TMDL/PBIR preview settings under File > Options and settings > Options > Preview features, restart and retry. Refer to Microsoft's version-specific documentation; setting names can change.
3. Expect no cached imported data on first open. The package contains Import-mode model definitions and CSV data, not a saved VertiPaq cache. If prompted about a source error from an empty DataRoot, continue to Transform data to set it.
4. Home > Transform data > Edit parameters: set `DataRoot` to the root, for example `C:\AP`. Do not select `data/model` or a numbered project folder. No quotes are needed in the parameter dialog. In Manage Parameters it is a required Text parameter. Close & Apply, then Refresh.
5. Confirm all tables load and relationships match `docs/Data_Contract.json`. Date tables have a unique Date key and Time category; if Desktop requests it, mark DimDate as the date table using Date. Keep the scenario and ReportNotes tables disconnected.
6. Run `queries/Desktop_Reconciliation.dax` in DAX query view. These unfiltered queries operate outside report-page slicers. Compare with README baselines and `shared/data_summary.json`; round-off tolerance for ratios is 0.000001. Counts must match exactly.
7. Visit every visible page. Confirm no field errors, clipped labels, empty required visuals or unexpected blank totals. Test slicers, clear buttons, navigation, tooltips, cross-filtering and drill-through. See the per-project checklist for expected cases.
8. Save the editable PBIP. Then File > Save As > Power BI file (.pbix), using the target filename in the project brief. Do not rename file extensions. Close and reopen the saved PBIX, refresh and repeat headline checks. Record PBIX size, refresh time, file-open time and the actual Desktop version; none were measured in this environment.
9. Relocate a copy of the entire root to another folder, change DataRoot and refresh again. This is the required Desktop relocation test; the delivered Python path checks do not replace it. If publishing later, configure credentials/refresh and role memberships in your own environment.
10. Export actual screenshots and PDFs only after rendering is verified. Save them under that project's `exports` folder, with date, Desktop version and active filters. Keep this delivery's analytical PDFs labelled separately.

## If your Desktop release cannot open the metadata

Do not claim a working report. Preserve its exact error and upgrade to a current supported release. The offline validators reduce structural risk but cannot prove Desktop compatibility. For a manual rebuild, create a blank PBIX, create the Text parameter DataRoot, then create one blank query per table using the supplied `.m` files. Load the tables, recreate the contract's active single-direction relationships and use the KPI dictionary/Measures.dax to add each measure individually (the text file is reference material, not a single runnable DAX query). Apply formats, sort columns, date-table settings and the theme. Use `docs/Visual_Bindings.csv` and `docs/Page_Catalogue.json` to rebuild pages. This fallback is fully specified but should be used only if the authored PBIP cannot be opened.

## Visual and filter acceptance

Clear slicer buttons clear page slicers, not deliberate fixed page filters. This preserves the Project 3 executive 2025 scope and the Qatar/Doha comparison scope. Native drill-through uses the route field on Project 2's Airport and routes page: right-click a route, drill through to Source records, confirm the route and flight keys, then Back. Normal Desktop edit mode may require Ctrl+click on navigation buttons; reading mode does not.

The survey's generic rating measures deliberately return blank unless one question is in context. Its matrix grand total across different questions is blank; this prevents an unexplained composite. The dedicated Overall measures always use Q7ALL and respect passenger-segment filters. Survey low-base warnings are descriptive screening rules, not statistical confidence intervals. All ratio grand totals must recompute from sums, not average displayed percentages.

Project 3 uses month-level facts linked to the first calendar day of each month. Use Year/YearMonth slicers; arbitrary daily selections are not meaningful. Select one year for annual YoY interpretation. The completeness guard requires prior-year records for all currently observed months in scope; it cannot distinguish an unreported zero-activity month from missing upstream reporting. Confirm full 12-month coverage in the reconciliation table before making annual growth claims.

## Expected security example

Project 2 contains the illustrative `SFO_Origin_Example` role. In Modeling > View as, that role should leave 144,495 scheduled flights, all originating at SFO. It is an origin restriction, not all flights touching SFO. Confirm destination and cause tables filter appropriately. No service members were assigned; report consumers with edit rights may have broader access. Treat service security testing as a separate deployment acceptance step.
