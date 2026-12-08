let
    Root = if Text.Trim(DataRoot) = "" then error "Set the DataRoot parameter to the extracted portfolio folder before refreshing." else Text.TrimEnd(DataRoot, {"/", "\"}),
    Source = Csv.Document(File.Contents(Root & "/03_International_Route_Demand_and_Capacity/data/model/DimDate.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(Nulls, {{"Date", type date}, {"Year", Int64.Type}, {"MonthNumber", Int64.Type}, {"MonthName", type text}, {"YearMonth", type text}, {"Quarter", type text}, {"DayOfWeek", type text}}, "en-US")
in
    Typed
