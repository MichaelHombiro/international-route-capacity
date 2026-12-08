-- GoogleSQL. Replace YOUR_PROJECT and YOUR_BUCKET. Cloud execution/dry run NOT performed.
-- Fixed snapshot; run only in your own empty portfolio datasets. CREATE OR REPLACE updates these portfolio objects.


-- This path publishes the prepared Python model outputs; it does not claim SQL recreated every dimension.

CREATE OR REPLACE EXTERNAL TABLE `YOUR_PROJECT.p3_raw.model_DimCarrier`
OPTIONS(format="PARQUET", uris=["gs://YOUR_BUCKET/p3/model/DimCarrier.parquet"]);

CREATE OR REPLACE TABLE `YOUR_PROJECT.p3_curated.DimCarrier`
AS SELECT * FROM `YOUR_PROJECT.p3_raw.model_DimCarrier`;

CREATE OR REPLACE EXTERNAL TABLE `YOUR_PROJECT.p3_raw.model_DimRoute`
OPTIONS(format="PARQUET", uris=["gs://YOUR_BUCKET/p3/model/DimRoute.parquet"]);

CREATE OR REPLACE TABLE `YOUR_PROJECT.p3_curated.DimRoute`
AS SELECT * FROM `YOUR_PROJECT.p3_raw.model_DimRoute`;

CREATE OR REPLACE EXTERNAL TABLE `YOUR_PROJECT.p3_raw.model_DimDate`
OPTIONS(format="PARQUET", uris=["gs://YOUR_BUCKET/p3/model/DimDate.parquet"]);

CREATE OR REPLACE TABLE `YOUR_PROJECT.p3_curated.DimDate`
AS SELECT * REPLACE(DATE(Date) AS Date) FROM `YOUR_PROJECT.p3_raw.model_DimDate`;

CREATE OR REPLACE EXTERNAL TABLE `YOUR_PROJECT.p3_raw.model_FactSegment`
OPTIONS(format="PARQUET", uris=["gs://YOUR_BUCKET/p3/model/FactSegment.parquet"]);

CREATE OR REPLACE TABLE `YOUR_PROJECT.p3_curated.FactSegment`
PARTITION BY MonthDate
CLUSTER BY CarrierID, RouteKey
AS SELECT * REPLACE(DATE(MonthDate) AS MonthDate) FROM `YOUR_PROJECT.p3_raw.model_FactSegment`;

CREATE OR REPLACE EXTERNAL TABLE `YOUR_PROJECT.p3_raw.model_CapacityScenario`
OPTIONS(format="PARQUET", uris=["gs://YOUR_BUCKET/p3/model/CapacityScenario.parquet"]);

CREATE OR REPLACE TABLE `YOUR_PROJECT.p3_curated.CapacityScenario`
AS SELECT * FROM `YOUR_PROJECT.p3_raw.model_CapacityScenario`;

CREATE OR REPLACE EXTERNAL TABLE `YOUR_PROJECT.p3_raw.model_ReportNotes`
OPTIONS(format="PARQUET", uris=["gs://YOUR_BUCKET/p3/model/ReportNotes.parquet"]);

CREATE OR REPLACE TABLE `YOUR_PROJECT.p3_curated.ReportNotes`
AS SELECT * FROM `YOUR_PROJECT.p3_raw.model_ReportNotes`;
