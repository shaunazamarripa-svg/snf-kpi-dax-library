# Measure catalog

Every visible measure, its business definition and its format string. Generated from the comments in `measures/`.

| Folder | Measure | Definition | Format |
|---|---|---|---|
| Census | [`Census Days`](../measures/01_census.dax) | Resident days in the selected period (one resident in-house for one day = one census day). The base measure for every census KPI. | `#,0` |
| Census | [`Days in Period`](../measures/01_census.dax) | Calendar days in the current filter context that have census rows. Uses the Census table rather than 'Date' so future dates in the date dimension do not dilute averages. | `#,0` |
| Census | [`Average Daily Census`](../measures/01_census.dax) | Average number of residents in-house per day. | `#,0.0` |
| Census | [`Licensed Bed Days`](../measures/01_census.dax) | Licensed beds available across the selected facilities for every day in the period. Beds are taken from the Facility dimension, not from the Census fact, so a facility with zero census still counts. | `#,0` |
| Census | [`Occupancy %`](../measures/01_census.dax) | Share of licensed bed days that were occupied. Ignores the payer filter on purpose: occupancy is a facility measure, so slicing by payer should not shrink the denominator. | `0.0%` |
| Census | [`Ending Census`](../measures/01_census.dax) | Census on the last day of the selected period. Use on cards that say "in-house today" rather than averaging across the period. | `#,0` |
| Census | [`Occupancy % PY`](../measures/01_census.dax) | Occupancy for the same period one year earlier. Requires 'Date' marked as a date table. | `0.0%` |
| Census | [`Occupancy % vs PY`](../measures/01_census.dax) | Change in occupancy versus the prior year, in percentage points. | `+0.0%;-0.0%;0.0%` |
| Payer Mix | [`Payer Mix %`](../measures/02_payer_mix.dax) | Share of census days paid by the payer(s) in context, out of all payers for the same facilities and period. | `0.0%` |
| Payer Mix | [`Skilled Mix %`](../measures/02_payer_mix.dax) | Share of census days under Medicare Part A or Medicare Advantage. Skilled mix drives revenue per day in a skilled nursing facility. | `0.0%` |
| Payer Mix | [`Medicaid Mix %`](../measures/02_payer_mix.dax) | Share of census days under Medicaid. | `0.0%` |
| Payer Mix | [`Skilled Average Daily Census`](../measures/02_payer_mix.dax) | Average daily census for skilled payers only. | `#,0.0` |
| Payer Mix | [`Estimated Census Revenue`](../measures/02_payer_mix.dax) | Census days valued at each payer's illustrative daily rate. The rates in the synthetic data are NOT real reimbursement rates. | `$#,0` |
| Payer Mix | [`Revenue per Patient Day`](../measures/02_payer_mix.dax) | Estimated revenue per census day across the payer mix. | `$#,0.00` |
| Stays And Outcomes | [`Admissions`](../measures/03_stays_and_outcomes.dax) | Stays admitted in the period. | `#,0` |
| Stays And Outcomes | [`Discharges`](../measures/03_stays_and_outcomes.dax) | Stays discharged in the period (uses the inactive discharge-date relationship). Stays still in-house are excluded. | `#,0` |
| Stays And Outcomes | [`Net Admissions`](../measures/03_stays_and_outcomes.dax) | Admissions minus discharges. Positive = census building. | `+#,0;-#,0;0` |
| Stays And Outcomes | [`Average Length of Stay`](../measures/03_stays_and_outcomes.dax) | Average length of stay, in days, for stays DISCHARGED in the period. Measuring on discharge avoids counting open stays as short. | `#,0.0` |
| Stays And Outcomes | [`Short-Stay ALOS`](../measures/03_stays_and_outcomes.dax) | Average length of stay for short-stay (rehab) discharges. | `#,0.0` |
| Stays And Outcomes | [`Return to Hospital %`](../measures/03_stays_and_outcomes.dax) | Share of discharges that went back to an acute hospital. A leading indicator for hospital partners and value-based contracts. | `0.0%` |
| Stays And Outcomes | [`Discharge to Community %`](../measures/03_stays_and_outcomes.dax) | Share of discharges that went home or to the community. | `0.0%` |
| Stays And Outcomes | [`Readmissions within 30 Days`](../measures/03_stays_and_outcomes.dax) | Admissions where the same resident was discharged from any facility in the prior 30 days. Evaluated row by row, so keep the visual grain at month or higher on large models. | `#,0` |
| Stays And Outcomes | [`Readmission Rate 30 Day`](../measures/03_stays_and_outcomes.dax) | 30-day readmissions as a share of admissions. | `0.0%` |
| Accounts Receivable | [`Billed Amount`](../measures/04_accounts_receivable.dax) | Amount billed on invoices dated in the period. | `$#,0` |
| Accounts Receivable | [`Cash Collected`](../measures/04_accounts_receivable.dax) | Cash received in the period, by paid date. | `$#,0` |
| Accounts Receivable | [`Collection Rate`](../measures/04_accounts_receivable.dax) | Cash collected on invoices billed in the period, divided by the amount billed. Measures payer performance on a cohort basis. | `0.0%` |
| Accounts Receivable | [`AR As Of Date`](../measures/04_accounts_receivable.dax) | The "as of" date for every AR measure: the last date in the current date filter. Selecting December 2025 means "AR at 31 Dec 2025". | `yyyy-mm-dd` |
| Accounts Receivable | [`AR Balance`](../measures/04_accounts_receivable.dax) | Outstanding balance at the as-of date. An invoice counts if it was billed on or before the as-of date; its payment counts only if it was received on or before that date. Short-paid balances stay in AR. | `$#,0` |
| Accounts Receivable | [`AR Balance by Age`](../measures/04_accounts_receivable.dax) | AR balance in each aging bucket (days since invoice date at the as-of date). Put 'Aging Bucket'[Bucket] on the axis. | `$#,0` |
| Accounts Receivable | [`AR Over 90 %`](../measures/04_accounts_receivable.dax) | Share of AR older than 90 days at the as-of date. | `0.0%` |
| Accounts Receivable | [`Days in AR`](../measures/04_accounts_receivable.dax) | Days in AR = AR balance / average daily billing over the 90 days ending at the as-of date. Lower is better. | `#,0.0` |
| Accounts Receivable | [`Open Invoices`](../measures/04_accounts_receivable.dax) | Number of invoices still carrying a balance at the as-of date. | `#,0` |
