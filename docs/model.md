# Semantic model

The measures assume this star schema, built from [synthetic-snf-data-generator](https://github.com/shaunazamarripa-svg/synthetic-snf-data-generator) and landed through the [fabric-lakehouse-blueprint](https://github.com/shaunazamarripa-svg/fabric-lakehouse-blueprint) Gold layer. Model naming follows the [powerbi-governance-framework](https://github.com/shaunazamarripa-svg/powerbi-governance-framework) standards.

```mermaid
erDiagram
    Facility ||--o{ Census : "Facility ID"
    Payer ||--o{ Census : "Payer ID"
    Date ||--o{ Census : "Date"
    Facility ||--o{ Stay : "Facility ID"
    Payer ||--o{ Stay : "Payer ID"
    Date ||--o{ Stay : "Admit Date (active)"
    Date |o--o{ Stay : "Discharge Date (inactive)"
    Facility ||--o{ Invoice : "Facility ID"
    Payer ||--o{ Invoice : "Payer ID"
    Date ||--o{ Invoice : "Invoice Date (active)"
    Date |o--o{ Invoice : "Paid Date (inactive)"
```

## Tables

| Model table | Source file | Grain | Columns the measures use |
|---|---|---|---|
| `Facility` | `dim_facility.csv` | One row per facility | `Facility ID`, `Region`, `Licensed Beds` |
| `Payer` | `dim_payer.csv` | One row per payer | `Payer ID`, `Payer Category`, `Daily Rate` (from `synthetic_daily_rate`) |
| `Date` | `dim_date.csv` | One row per day | `Date` (mark as date table) |
| `Census` | `fact_census_daily.csv` | Facility x payer x day | `Date`, `Census Count` |
| `Stay` | `fact_stay.csv` | One row per stay | `Resident ID`, `Admit Date`, `Discharge Date`, `Stay Type`, `Discharge Disposition` |
| `Invoice` | `fact_invoice.csv` | Stay x service month | `Invoice Date`, `Billed Amount`, `Paid Amount`, `Paid Date` |
| `Aging Bucket` | calculated table below | One row per bucket | `Bucket`, `Min Days`, `Max Days`, `Sort` |

All relationships are one-to-many, single direction, from dimension to fact. The two inactive relationships are turned on inside the measures that need them with `USERELATIONSHIP`, so report authors never have to think about them.

## Aging Bucket (disconnected)

```dax
Aging Bucket =
DATATABLE (
    "Bucket", STRING, "Min Days", INTEGER, "Max Days", INTEGER, "Sort", INTEGER,
    {
        { "0-30", 0, 30, 1 },
        { "31-60", 31, 60, 2 },
        { "61-90", 61, 90, 3 },
        { "91-120", 91, 120, 4 },
        { "120+", 121, 100000, 5 }
    }
)
```

Sort `Bucket` by `Sort`. Do not relate it to anything: `AR Balance by Age` reads the bucket bounds from the filter context.

## Row-level security

Restrict by `Facility[Region]` or a facility-to-user mapping table, as described in the governance framework's [RLS standards](https://github.com/shaunazamarripa-svg/powerbi-governance-framework/blob/main/docs/rls-standards.md). Every measure here respects facility filters. `Readmissions within 30 Days` deliberately looks across all facilities for the prior discharge, because a resident discharged from one building and admitted to another is still a readmission. Under RLS, it only sees stays the user is allowed to see, so the measure undercounts for single-facility users. That is the correct, safe behaviour, but it is worth saying out loud on the report.
