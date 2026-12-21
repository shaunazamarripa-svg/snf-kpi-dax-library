# snf-kpi-dax-library

Documented, tested **DAX measures for skilled nursing operations**: census, occupancy, payer mix, admissions and outcomes, and accounts receivable. Every measure has a plain-English definition, a format string, and an expected value you can check your own model against.

![AR dashboard built on these measures, synthetic data](docs/ar-dashboard.png)

It runs on the fully fictional data from [synthetic-snf-data-generator](https://github.com/shaunazamarripa-svg/synthetic-snf-data-generator). No PHI, and nothing here comes from any employer's systems.

## Why this exists

Most healthcare dashboards fail on definitions, not visuals. "Occupancy" quietly changes when someone slices by payer. "Length of stay" counts residents who have not left yet. "AR" means one thing to the business office and another to the CFO. This library writes each definition down once, encodes it once, and proves it with numbers.

## What is in the repo

| Path | Contents |
|---|---|
| [`measures/01_census.dax`](measures/01_census.dax) | Census days, average daily census, licensed bed days, occupancy, prior-year comparison |
| [`measures/02_payer_mix.dax`](measures/02_payer_mix.dax) | Payer mix, skilled mix, Medicaid mix, revenue per patient day |
| [`measures/03_stays_and_outcomes.dax`](measures/03_stays_and_outcomes.dax) | Admissions, discharges, ALOS, return-to-hospital, discharge to community, 30-day readmissions |
| [`measures/04_accounts_receivable.dax`](measures/04_accounts_receivable.dax) | Billed, collected, collection rate, AR balance as of any date, aging buckets, days in AR |
| [`docs/model.md`](docs/model.md) | The star schema, relationships (including the two inactive ones) and the aging bucket table |
| [`docs/measure-catalog.md`](docs/measure-catalog.md) | All 32 measures with definitions and formats |
| [`docs/expected-results.md`](docs/expected-results.md) | Expected values for six filter scenarios |
| [`validation/expected_results.py`](validation/expected_results.py) | Recomputes every expected value in pandas, independently of DAX |

## Design decisions worth stealing

- **Occupancy ignores the payer filter.** Slicing by Medicaid should show Medicaid's share of beds, not a smaller denominator. `Occupancy %` removes the payer filter from licensed bed days.
- **Length of stay is measured on discharge.** Open stays are excluded, so a building full of new admissions does not look like it has short stays.
- **AR is a point-in-time balance.** `AR Balance` takes the last date in the filter as its "as of" date, counts invoices billed by then, and subtracts only payments received by then. Pick September and you see AR as it stood on 30 September, not today's balance.
- **Inactive relationships stay inside measures.** Discharge date and paid date are related to the date table but inactive, and only the measures that need them turn them on.
- **Readmissions look across facilities**, because a resident discharged from one building and admitted to another is still a readmission. See the RLS note in [`docs/model.md`](docs/model.md).

## How to use it

1. Generate the data: `python generate_snf_data.py --seed 42 --out output`.
2. Build the model in [`docs/model.md`](docs/model.md) (Power BI Desktop with Import, or a Direct Lake model over the blueprint's Gold lakehouse).
3. Paste the measures in with Tabular Editor or the DAX query view, or copy them one at a time.
4. Run `python validation/expected_results.py --data output` and compare each scenario against a table visual with the same filters.

Measures were written for current Power BI semantic models and use only standard DAX functions. The expected values are computed independently in Python, so a mismatch points to a modeling or relationship difference you should understand before trusting the number.

## Example result

All facilities, calendar 2025, seed 42:

| Measure | Value |
|---|---:|
| Average Daily Census | 309.9 |
| Occupancy % | 84.7% |
| Skilled Mix % | 11.7% |
| Short-Stay ALOS | 38.3 days |
| Return to Hospital % | 19.5% |

These are synthetic numbers for testing. Never use them as benchmarks for real operations.

![Census and occupancy page, synthetic data](docs/census-dashboard.png)

## Related repos

- [synthetic-snf-data-generator](https://github.com/shaunazamarripa-svg/synthetic-snf-data-generator): the data
- [fabric-lakehouse-blueprint](https://github.com/shaunazamarripa-svg/fabric-lakehouse-blueprint): the pipeline that lands it
- [powerbi-governance-framework](https://github.com/shaunazamarripa-svg/powerbi-governance-framework): the standards these measures follow
- [tsql-healthcare-patterns](https://github.com/shaunazamarripa-svg/tsql-healthcare-patterns): the same KPIs in T-SQL

## License

MIT. Built by [Shauna Zamarripa](https://www.linkedin.com/in/shaunazamarripa/).
