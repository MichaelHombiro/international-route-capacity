-- GoogleSQL. Replace YOUR_PROJECT and YOUR_BUCKET. Cloud execution/dry run NOT performed.
-- Fixed snapshot; run only in your own empty portfolio datasets. CREATE OR REPLACE updates these portfolio objects.
CREATE OR REPLACE TABLE `YOUR_PROJECT.p3_stage.segments`
PARTITION BY MonthDate CLUSTER BY CarrierID, OriginAirportID, DestAirportID AS
SELECT DATE(SAFE_CAST(YEAR AS INT64),SAFE_CAST(MONTH AS INT64),1) MonthDate,
 SAFE_CAST(AIRLINE_ID AS INT64) CarrierID, UNIQUE_CARRIER Carrier,
 UNIQUE_CARRIER_ENTITY CarrierEntity,
 SAFE_CAST(ORIGIN_AIRPORT_ID AS INT64) OriginAirportID,ORIGIN,
 SAFE_CAST(DEST_AIRPORT_ID AS INT64) DestAirportID,DEST,
 SAFE_CAST(AIRCRAFT_TYPE AS INT64) AircraftType,
 SAFE_CAST(AIRCRAFT_CONFIG AS INT64) AircraftConfig,CLASS ServiceClass,
 SAFE_CAST(PASSENGERS AS FLOAT64) Passengers, SAFE_CAST(SEATS AS FLOAT64) Seats,
 SAFE_CAST(DEPARTURES_PERFORMED AS FLOAT64) DeparturesPerformed,
 SAFE_CAST(DISTANCE AS FLOAT64) DistanceMiles,SourceFile,SAFE_CAST(SourceRow AS INT64) SourceRow
FROM `YOUR_PROJECT.p3_raw.source`
WHERE CLASS='F' AND SAFE_CAST(AIRCRAFT_CONFIG AS INT64) IN(1,3);

CREATE OR REPLACE VIEW `YOUR_PROJECT.p3_curated.route_month` AS
SELECT MonthDate,CarrierID,Carrier,OriginAirportID,DestAirportID,ORIGIN,DEST,
 SUM(Passengers) PassengerSegments,SUM(Seats) Seats,SUM(DeparturesPerformed) Departures,
 SAFE_DIVIDE(SUM(Passengers),SUM(Seats)) SeatUtilization,
 SAFE_DIVIDE(SUM(Passengers*DistanceMiles),SUM(Seats*DistanceMiles)) DistanceWeightedLoadFactor
FROM `YOUR_PROJECT.p3_stage.segments` GROUP BY 1,2,3,4,5,6,7;
