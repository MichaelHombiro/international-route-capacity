# International route demand and capacity

**Independent aviation analytics portfolio · Power BI / SQL / Python**

International US-endpoint segments, January 2023–December 2025. Official public records support a specific management question, with visible definitions, denominators and limitations.

## Measured findings

- 236,326 retained source-grain records from 323,489 raw rows.
- QR Doha–US, 2025: 3,220,140 passenger segments and 3,523,816 seats; utilization 91.38%.
- Against the same 12 months of 2024, passenger segments fell 5.37% and seats fell 5.78%.

## Explore the work

- [Management brief](03_International_Route_Demand_and_Capacity/docs/Management_Brief.md) and [one-page PDF](03_International_Route_Demand_and_Capacity/docs/03_Management_Brief.pdf)
- [Business requirements](03_International_Route_Demand_and_Capacity/docs/Business_Brief.md), [data contract](03_International_Route_Demand_and_Capacity/docs/Data_Contract.json) and [model diagram](03_International_Route_Demand_and_Capacity/docs/Model_Diagram.md)
- [DAX measures](03_International_Route_Demand_and_Capacity/queries/Measures.dax), [Power Query](03_International_Route_Demand_and_Capacity/queries) and [GoogleSQL](03_International_Route_Demand_and_Capacity/sql)
- [Page layouts and bindings](03_International_Route_Demand_and_Capacity/docs/Visual_Bindings.csv), [source manifest](Sources.csv) and [validation](03_International_Route_Demand_and_Capacity/docs/Validation_Report.md)
- [Proposed GCP architecture](shared/GCP_Architecture_and_Runbook.md)

## Download and open

The source repository contains editable report/model definitions. Actual raw and prepared data are distributed as a [data release](https://github.com/MichaelHombiro/international-route-capacity/releases/tag/v1.0.0-pbip) to keep large duplicate CSV/Parquet files out of Git history.

1. Download this repository using **Code > Download ZIP**, then extract it to a short path such as `C:\AP`.
2. Run `python prepare_data.py` (Python 3.11+), or download `international-route-capacity-data.zip` from the release and run `python prepare_data.py --archive PATH_TO_ZIP`. This verifies the archive hash and puts data at the required paths.
3. Open `03_International_Route_Demand_and_Capacity/03_International_Route_Demand_and_Capacity.pbip` in current standard Windows Power BI Desktop. Set **DataRoot** to this repository's root, above the numbered folder. Alternatively, close Desktop and run `python configure_DataRoot.py` first.
4. Refresh, run `queries/Desktop_Reconciliation.dax` and complete the supplied Desktop acceptance checklist. Save as a genuine `.pbix`, close and reopen it only after these checks pass.

To rebuild from the packaged raw records: install `requirements.txt`, then run `python rebuild.py`. This standalone wrapper rebuilds only this project and resets DataRoot. It replaces generated files, so preserve manual edits first. The original preparation functions and PBIR/TMDL generation logic are retained. GoogleSQL is supplied separately and is not cloud-executed by this command.

The shared Windows and architecture guides originated in the three-project portfolio. References to other numbered projects are context; this repository contains project 3 only. Its root wrapper replaces the original all-project rebuild command. [Original snapshot summary](shared/data_summary.json) provides expected metrics.

## Validation and limits

Original source processing and independent local reconciliations passed; this project's evidence is in `shared` and `validation`. The three-project source package passed 104 data/static checks and regenerated 18 CSV tables unchanged. These are local-data and structural checks, **not Power BI Desktop runtime tests**.

- PBIP/PBIR/TMDL source is provided; **native PBIX creation and Desktop refresh, rendering and DAX validation are pending**.
- BigQuery scripts were authored and locally parsed; cloud dry runs and execution are pending.
- The Alteryx example belongs to the separate airport-experience project.
- The project was built with AI assistance. It is an independent case study, with no claim of airline employment, production deployment, endorsement or achieved business uplift.

The standalone repository rebuild also reproduced every model CSV byte-for-byte; see [standalone rebuild evidence](shared/Standalone_Rebuild_Validation.json).

For detailed scope and rights, see [source rights and retrieval](shared/Source_Rights_and_Retrieval.md). Source dates are observation dates, separate from portal updates. Any capacity scenario is explicitly hypothetical.
