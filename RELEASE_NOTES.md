# Initial PBIP source and data release

Independent aviation analytics case study, based on official public records.

Included: editable Power BI PBIP/PBIR/TMDL definitions, DAX and Power Query, SQL, management brief, data contract, source manifests, and local validation evidence. The attached data archive includes source records and prepared CSV/Parquet files.

## Open the project

1. Download and extract the repository source.
2. Run `python prepare_data.py` from its root, or supply the downloaded data archive with `--archive`.
3. Run `python configure_DataRoot.py` with Desktop closed; open the supplied PBIP and follow `shared/Windows_Desktop_Guide.md`.

Data archive: `international-route-capacity-data.zip`  
SHA-256: `10f7ecc3cddad4c234959c6f24d6eed493f3e97a18ddbaaaa28201ea2fa5fa14`

## Validation and status

The standalone rebuild reproduced all model CSV files byte-for-byte. The original three-project portfolio passed 104 local data/static checks. Power BI Desktop refresh, report rendering, DAX runtime verification and native PBIX export remain pending. BigQuery execution remains pending. This release is marked **pre-release** until Desktop acceptance is completed.

The project is independent and AI-assisted. It makes no claim of airline endorsement, employment or achieved business uplift.
