# Sources, coverage and rights

Every raw file or exact extract and prepared model table is included. Sources.csv provides URLs/export steps, retrieval date, observed period, row counts, grain, filters, sampling and SHA-256. Portal modification dates are metadata, not observation dates.

## SFO 2018 survey

Publisher: San Francisco International Airport through DataSF. Landing: https://data.sf.gov/Transportation/2018-SFO-Customer-Survey/3w8r-nuxp. CSV: https://data.sf.gov/api/views/3w8r-nuxp/rows.csv?accessType=DOWNLOAD. The dataset metadata explicitly names the Open Data Commons Public Domain Dedication and License: https://opendatacommons.org/licenses/pddl/1.0/. The original CSV and metadata are supplied.

Official dictionary listing: https://catalog.data.gov/dataset/2018-sfo-customer-survey-data-dictionary. Companion XLSX: https://data.sf.gov/download/wkh6-n369/application/vnd.openxmlformats-officedocument.spreadsheetml.sheet. The workbook was downloaded and inspected for actual weights, scales, purpose/frequency and NETPRO coding. Its separate metadata did not expose an explicit redistribution license. Accordingly, the workbook itself is not redistributed here; the exact official retrieval route is supplied in retrieve_survey.py. The dictionary folder contains its metadata and the factual code/scale definitions used in this model, clearly labelled as a selected transcription rather than the whole official workbook. No earlier-year comparison is included because harmonized multi-year question equivalence was not established.

## BTS Reporting Carrier On-Time Performance

Publisher: US Department of Transportation, Bureau of Transportation Statistics. Source: https://www.bts.gov/browse-statistical-products-and-data/bts-publications/airline-service-quality-performance-234-time. Dictionary: https://transtats.bts.gov/DL_SelectFields.aspx?QO_fu146_anzr=&gnoyr_VQ=FGJ. Twelve exact scoped extracts preserve every field from the source monthly CSV and every 2025 flight with SFO or JFK as an endpoint. Source ZIP and extract hashes are separate in the manifests; the large original nationwide ZIPs are retrieved by the script and not duplicated in the delivery. All other airports without an SFO/JFK endpoint are deliberately excluded, not sampled.

## BTS T-100 International Segment (All Carriers)

Coverage: https://transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FJE. Export: https://transtats.bts.gov/DL_SelectFields.aspx?QO_fu146_anzr=&gnoyr_VQ=FJE. The retriever GETs the publisher form/cookies/hidden ASP.NET fields, selects all 43 columns, Geography=All, Period=All and each Year 2023/2024/2025, then POSTs the Download action and verifies a ZIP and 12 months. Complete returned annual ZIPs are supplied before filtering.

Official lookups: https://transtats.bts.gov/Download_Lookup.asp?Y11x72=Y_fReivPR_PYNff and https://transtats.bts.gov/Download_Lookup.asp?Y11x72=Y_NVePeNSg_PbaSVT. F means scheduled passenger/cargo; configurations 1 (passenger) and 3 (combined passenger/freight) are retained. Freight-only 2, seaplane 4 and other classes are excluded with counts, preserving legitimate aircraft/entity rows in retained scope.

## Rights basis for federal factual data

The BTS downloads are US DOT statistical factual datasets, not licensed airline logos, images or proprietary records. DOT's public-data policy describes public access and reuse, subject to applicable exceptions: https://www.transportation.gov/sites/dot.gov/files/2023-04/Policy%20-%20Data%20Management%20-%201351.34.pdf. Sources.csv links this policy rather than inventing a named Creative Commons license. Factual definitions/code lookups used here are attributed to BTS. This package does not assert rights over third-party trademarks or imply endorsement. Public accessibility by itself was not treated as a license.

## Audit detail

Project 2 SourceRow is the row within the packaged scoped monthly extract, not the original nationwide CSV line number. Its natural flight key permits reconciliation to the publisher file. Project 3 SourceFileRow is the row within the original annual CSV member. CSV formatting of the flight extracts is normalized by pandas while preserving the selected field values; the extract hash is not expected to equal the original ZIP hash. CapacityScenario contains five explicitly labelled analyst assumptions; ReportNotes and calendars are derived metadata, not observed passenger events.
