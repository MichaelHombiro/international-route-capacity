-- GoogleSQL. Replace YOUR_PROJECT and YOUR_BUCKET. Cloud execution/dry run NOT performed.
-- Fixed snapshot; run only in your own empty portfolio datasets. CREATE OR REPLACE updates these portfolio objects.
CREATE SCHEMA IF NOT EXISTS `YOUR_PROJECT.p3_raw` OPTIONS(location="US");
CREATE SCHEMA IF NOT EXISTS `YOUR_PROJECT.p3_stage` OPTIONS(location="US");
CREATE SCHEMA IF NOT EXISTS `YOUR_PROJECT.p3_curated` OPTIONS(location="US");
CREATE OR REPLACE EXTERNAL TABLE `YOUR_PROJECT.p3_raw.source`
OPTIONS(format="PARQUET", uris=["gs://YOUR_BUCKET/p3/raw/source_projection.parquet"]);
