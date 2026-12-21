"""Compute expected values for every measure in this library, in plain pandas.

Run the generator first:
    python generate_snf_data.py --seed 42 --out output     (synthetic-snf-data-generator)
Then:
    python validation/expected_results.py --data path/to/output

Build the model in docs/model.md, put the same filters on a table visual,
and every number should match to the rounding shown. If one does not, the
DAX or the model relationships differ from the documented definition.
"""
import argparse
from pathlib import Path

import pandas as pd

SKILLED = {"Medicare", "Medicare Advantage"}
BUCKETS = [("0-30", 0, 30), ("31-60", 31, 60), ("61-90", 61, 90), ("91-120", 91, 120), ("120+", 121, 100000)]


def load(d: Path):
    r = lambda n, **k: pd.read_csv(d / f"{n}.csv", **k)
    return dict(
        fac=r("dim_facility"),
        pay=r("dim_payer"),
        cen=r("fact_census_daily", parse_dates=["date"]),
        stay=r("fact_stay", parse_dates=["admit_date", "discharge_date"]),
        inv=r("fact_invoice", parse_dates=["invoice_date", "paid_date"]),
    )


def census_kpis(t, start, end, facilities=None):
    c = t["cen"][(t["cen"].date >= start) & (t["cen"].date <= end)]
    f = t["fac"]
    if facilities:
        c, f = c[c.facility_id.isin(facilities)], f[f.facility_id.isin(facilities)]
    c = c.merge(t["pay"], on="payer_id")
    days = c.date.nunique()
    cd = c.census_count.sum()
    beds = f.licensed_beds.sum() * days
    skilled = c[c.payer_category.isin(SKILLED)].census_count.sum()
    revenue = (c.census_count * c.synthetic_daily_rate).sum()
    last = c.date.max()
    return {
        "Census Days": cd,
        "Days in Period": days,
        "Average Daily Census": cd / days,
        "Licensed Bed Days": beds,
        "Occupancy %": cd / beds,
        "Ending Census": c[c.date == last].census_count.sum(),
        "Skilled Mix %": skilled / cd,
        "Medicaid Mix %": c[c.payer_category == "Medicaid"].census_count.sum() / cd,
        "Revenue per Patient Day": revenue / cd,
    }


def stay_kpis(t, start, end, facilities=None):
    s = t["stay"]
    allstays = s
    if facilities:
        s = s[s.facility_id.isin(facilities)]
    adm = s[(s.admit_date >= start) & (s.admit_date <= end)]
    dis = s[(s.discharge_date >= start) & (s.discharge_date <= end)]
    los = (dis.discharge_date - dis.admit_date).dt.days
    short = dis[dis.stay_type == "short"]
    # prior discharge for same resident, any facility, on or before admit
    readmits = 0
    for _, row in adm.iterrows():
        prior = allstays[(allstays.resident_id == row.resident_id) & (allstays.discharge_date <= row.admit_date)].discharge_date
        if len(prior) and (row.admit_date - prior.max()).days <= 30:
            readmits += 1
    return {
        "Admissions": len(adm),
        "Discharges": len(dis),
        "Net Admissions": len(adm) - len(dis),
        "Average Length of Stay": los.mean(),
        "Short-Stay ALOS": (short.discharge_date - short.admit_date).dt.days.mean(),
        "Return to Hospital %": (dis.discharge_disposition == "Hospital Readmission").mean(),
        "Discharge to Community %": dis.discharge_disposition.isin(["Home", "Assisted Living"]).mean(),
        "Readmissions within 30 Days": readmits,
        "Readmission Rate 30 Day": readmits / len(adm) if len(adm) else float("nan"),
    }


def ar_kpis(t, as_of, start=None, facilities=None):
    i = t["inv"]
    if facilities:
        i = i[i.facility_id.isin(facilities)]
    billed_in_period = i[(i.invoice_date >= start) & (i.invoice_date <= as_of)] if start is not None else i[i.invoice_date <= as_of]
    o = i[i.invoice_date <= as_of].copy()
    paid_by = o.paid_date.notna() & (o.paid_date <= as_of)
    o["bal"] = o.billed_amount - o.paid_amount.where(paid_by, 0).fillna(0)
    o["age"] = (as_of - o.invoice_date).dt.days
    bal = o.bal.sum()
    b90 = i[(i.invoice_date > as_of - pd.Timedelta(days=90)) & (i.invoice_date <= as_of)].billed_amount.sum()
    out = {
        "Billed Amount": billed_in_period.billed_amount.sum(),
        "Collection Rate": billed_in_period.paid_amount.fillna(0).sum() / billed_in_period.billed_amount.sum(),
        "AR Balance": bal,
        "AR Over 90 %": o[o.age >= 91].bal.sum() / bal if bal else float("nan"),
        "Days in AR": bal / (b90 / 90) if b90 else float("nan"),
        "Open Invoices": int((~paid_by | (o.paid_amount < o.billed_amount)).sum()),
    }
    for name, lo, hi in BUCKETS:
        out[f"AR Balance by Age [{name}]"] = o[(o.age >= lo) & (o.age <= hi)].bal.sum()
    return out


def fmt(k, v):
    if "%" in k or "Rate" in k:
        return f"{v:.1%}"
    if any(w in k for w in ("Amount", "Balance", "Revenue")):
        return f"${v:,.2f}"
    if isinstance(v, float):
        return f"{v:,.1f}"
    return f"{v:,}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="output")
    ap.add_argument("--md", help="optional path to write a markdown table")
    a = ap.parse_args()
    t = load(Path(a.data))
    ts = pd.Timestamp
    scenarios = [
        ("Census", "All facilities, calendar 2025", census_kpis(t, ts("2025-01-01"), ts("2025-12-31"))),
        ("Census", "FAC-01, December 2025", census_kpis(t, ts("2025-12-01"), ts("2025-12-31"), ["FAC-01"])),
        ("Stays", "All facilities, calendar 2025", stay_kpis(t, ts("2025-01-01"), ts("2025-12-31"))),
        ("Stays", "FAC-02, Q3 2025", stay_kpis(t, ts("2025-07-01"), ts("2025-09-30"), ["FAC-02"])),
        ("AR", "All facilities, as of 30 Sep 2025 (billing = Q3 2025)", ar_kpis(t, ts("2025-09-30"), ts("2025-07-01"))),
        ("AR", "All facilities, as of 31 Dec 2025 (billing = Q4 2025)", ar_kpis(t, ts("2025-12-31"), ts("2025-10-01"))),
    ]
    lines = ["# Expected results (seed 42, default generator settings)", "",
             "Generated by `validation/expected_results.py`. Recreate a scenario's filters in Power BI and compare.", ""]
    for area, label, res in scenarios:
        lines += [f"## {area}: {label}", "", "| Measure | Expected |", "|---|---:|"]
        lines += [f"| {k} | {fmt(k, v)} |" for k, v in res.items()]
        lines.append("")
    text = "\n".join(lines)
    print(text)
    if a.md:
        Path(a.md).write_text(text)


if __name__ == "__main__":
    main()
