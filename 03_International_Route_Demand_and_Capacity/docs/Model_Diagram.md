```mermaid
flowchart TD
    DimDate["DimDate · one"] -->|"Date to MonthDate"| FactSegment["FactSegment · many"]
    DimCarrier["DimCarrier · one"] -->|"CarrierID to CarrierID"| FactSegment["FactSegment · many"]
    DimRoute["DimRoute · one"] -->|"RouteKey to RouteKey"| FactSegment["FactSegment · many"]
```

All relationships are active, many-to-one and single direction from dimension to fact. The flight-cause extension receives filters through FactFlight. Disconnected ReportNotes and CapacityScenario have no relationships.
