"""Build the self-contained interactive Plotly dashboard

Reads the analytic sample and writes ``dashboard.html`` with embedded Plotly.js
and tract data

Run after ``src/prepare_data.py``:

    python src/build_dashboard.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from plotly.offline import get_plotlyjs

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "processed" / "tracts_analysis.csv"
TEMPLATE = ROOT / "src" / "dashboard_template.html"
OUTPUT = ROOT / "dashboard.html"

# round numeric fields to keep the embedded JSON small
ROUNDING = {
    "w": 3,  # walkability index
    "m": 1,  # mental distress (%)
    "rb": 2,  # rent-burdened share (%)
    "inc": 0,  # median household income ($)
    "rent": 0,  # median gross rent ($)
    "renter": 1,  # renter share (%)
}


def _clean_text(value: object) -> str:
    """Return a trimmed string, using an empty string for missing values"""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return ""
    text = str(value).strip()
    return "" if text.lower() in {"nan", "none"} else text


def _clean_number(value: object, digits: int) -> float | None:
    """Return a rounded float, or None when the value is missing"""
    if value is None or pd.isna(value):
        return None
    return round(float(value), digits)


def build_records(frame: pd.DataFrame) -> list[dict]:
    """Convert the analytic sample into compact dashboard records"""
    records: list[dict] = []
    for row in frame.itertuples(index=False):
        record = {
            "id": _clean_text(row.tract_id),
            "st": _clean_text(row.state_abbr),
            "sn": _clean_text(row.state_name),
            "co": _clean_text(row.county_name),
            "cbsa": _clean_text(row.cbsa_name),
            "w": _clean_number(row.walkability_index, ROUNDING["w"]),
            "m": _clean_number(row.mental_distress_pct, ROUNDING["m"]),
            "rb": _clean_number(row.rent_burden_30plus_pct, ROUNDING["rb"]),
            "inc": _clean_number(row.median_household_income, ROUNDING["inc"]),
            "rent": _clean_number(row.median_gross_rent, ROUNDING["rent"]),
            "renter": _clean_number(row.renter_share_pct, ROUNDING["renter"]),
            "rbt": _clean_text(row.rent_burden_tier),
        }
        # a point needs both axes
        if record["w"] is None or record["m"] is None:
            continue
        # keep flags consistent with the rounded display values
        record["walkable"] = int(record["w"] >= 10.5)
        record["affordable"] = int(record["rb"] is not None and record["rb"] < 30)
        record["wa"] = int(record["walkable"] and record["affordable"])
        records.append(record)
    return records


def main() -> None:
    if not INPUT.exists():
        raise SystemExit(f"Missing {INPUT}. Run src/prepare_data.py first.")
    if not TEMPLATE.exists():
        raise SystemExit(f"Missing template {TEMPLATE}.")

    frame = pd.read_csv(INPUT, dtype={"tract_id": str, "county_fips": str})
    records = build_records(frame)

    payload = json.dumps(
        {
            "generated_from": "data/processed/tracts_analysis.csv",
            "n_tracts": len(records),
            "tracts": records,
        },
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    )
    # prevent "</script>" from closing the script tag
    payload = payload.replace("<", "\\u003c")

    template = TEMPLATE.read_text(encoding="utf-8")
    html = template.replace("__PLOTLY_JS__", get_plotlyjs()).replace(
        "__DATA_JSON__", payload
    )
    OUTPUT.write_text(html, encoding="utf-8")

    size_mb = OUTPUT.stat().st_size / (1024 * 1024)
    print(f"Wrote {OUTPUT.relative_to(ROOT)} ({size_mb:.1f} MB)")
    print(f"Embedded {len(records):,} tracts")


if __name__ == "__main__":
    main()
