-- GoogleSQL. Replace YOUR_PROJECT and YOUR_BUCKET. Cloud execution/dry run NOT performed.
-- Fixed snapshot; run only in your own empty portfolio datasets. CREATE OR REPLACE updates these portfolio objects.
-- Join to the EXACT prior-year month; LAG(12) alone would misalign missing months.
WITH matched AS (
 SELECT c.*,p.PassengerSegments PriorYearPassengers,p.Seats PriorYearSeats,
 SAFE_DIVIDE(c.PassengerSegments-p.PassengerSegments,p.PassengerSegments) PassengerGrowth,
 SAFE_DIVIDE(c.Seats-p.Seats,p.Seats) SeatGrowth
 FROM `YOUR_PROJECT.p3_curated.route_month` c
 LEFT JOIN `YOUR_PROJECT.p3_curated.route_month` p
 ON c.CarrierID=p.CarrierID AND c.OriginAirportID=p.OriginAirportID AND c.DestAirportID=p.DestAirportID
 AND p.MonthDate=DATE_SUB(c.MonthDate,INTERVAL 1 YEAR)
)
SELECT *,DENSE_RANK() OVER(PARTITION BY MonthDate,CarrierID ORDER BY PassengerSegments DESC) RouteVolumeRank
FROM matched WHERE Carrier='QR' AND (ORIGIN='DOH' OR DEST='DOH');

ASSERT (SELECT COUNT(*)=COUNT(DISTINCT TO_JSON_STRING(STRUCT(MonthDate,CarrierID,CarrierEntity,OriginAirportID,DestAirportID,AircraftType,AircraftConfig,ServiceClass))) FROM `YOUR_PROJECT.p3_stage.segments`) AS 'Full source grain unique';
ASSERT (SELECT COUNT(DISTINCT MonthDate)=36 FROM `YOUR_PROJECT.p3_stage.segments`) AS 'Thirty-six months';
SELECT SUM(Passengers) PassengerSegments,SUM(Seats) Seats,SUM(DeparturesPerformed) Departures,
 SAFE_DIVIDE(SUM(Passengers),SUM(Seats)) SeatUtilization,
 SAFE_DIVIDE(SUM(Passengers*DistanceMiles),SUM(Seats*DistanceMiles)) DistanceWeightedLoadFactor
FROM `YOUR_PROJECT.p3_stage.segments`;
