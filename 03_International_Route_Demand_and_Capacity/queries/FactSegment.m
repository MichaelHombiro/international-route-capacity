let
    Root = if Text.Trim(DataRoot) = "" then error "Set the DataRoot parameter to the extracted portfolio folder before refreshing." else Text.TrimEnd(DataRoot, {"/", "\"}),
    Source = Csv.Document(File.Contents(Root & "/03_International_Route_Demand_and_Capacity/data/model/FactSegment.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(Nulls, {{"SegmentKey", type text}, {"MonthDate", type date}, {"CarrierID", Int64.Type}, {"CarrierEntity", type text}, {"RouteKey", type text}, {"AircraftType", Int64.Type}, {"AircraftConfig", Int64.Type}, {"ServiceClass", type text}, {"Passengers", Int64.Type}, {"Seats", Int64.Type}, {"DeparturesPerformed", Int64.Type}, {"DeparturesScheduled", Int64.Type}, {"DistanceMiles", type number}, {"PassengerMiles", type number}, {"SeatMiles", type number}, {"ZeroSeatsFlag", Int64.Type}, {"SourceFile", type text}, {"SourceRow", Int64.Type}}, "en-US")
in
    Typed
