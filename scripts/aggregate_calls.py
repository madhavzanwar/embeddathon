"""Real KCC call volumes for the officer board: plain counting, no model, no text kept.

Counts every raw call by (state, district, year, month, crop, query type). Uses ONE source only, the
full archive (2017-2021): the 1M mirror overlaps it with an unknown sampling, so adding both would
double-count. Names are normalised exactly like scripts/clean_data.py (.title(), tabs/spaces trimmed)
so they match the corpus. Output: data/call_counts.json (committed; aggregate numbers only).

Usage: python scripts/aggregate_calls.py data/raw/kcc_full --out data/call_counts.json
"""
import argparse
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path


def norm(s) -> str:
    return " ".join(str(s or "").split()).title() or "Unknown"


def count_frames(frames) -> dict[str, Counter]:
    """frames: iterable of pandas DataFrames with StateName, DistrictName, Crop, QueryType, year, month.
    Returns three tables (small enough to commit): calls per district-month, per district-year-crop,
    per district-year-query type."""
    tabs = {"month": Counter(), "crop": Counter(), "query_type": Counter()}
    for t in frames:
        t = t.dropna(subset=["year", "month"]).copy()
        for col in ("StateName", "DistrictName", "Crop", "QueryType"):
            t[col] = t[col].map(norm)
        t["year"], t["month"] = t["year"].astype(int), t["month"].astype(int)
        for name, cols in (("month", ["StateName", "DistrictName", "year", "month"]),
                           ("crop", ["StateName", "DistrictName", "year", "Crop"]),
                           ("query_type", ["StateName", "DistrictName", "year", "QueryType"])):
            for k, n in t.groupby(cols).size().items():
                tabs[name][tuple(x.item() if hasattr(x, "item") else x for x in k)] += int(n)   # numpy ints -> int
    return tabs


def public_source(years: list, parts: int) -> str:
    """Public name of the archive for the board (UI request c): what it is, who made it, where our copy came from."""
    span = f"{years[0]}–{years[-1]}" if years else "years unknown"
    return (f"Kisan Call Centre query archive, {span} (Ministry of Agriculture & Farmers Welfare, GODL-India; "
            f"copy: Hugging Face AnmolNimmala0/kcc-farmer-query-transcripts, {parts:,} parts)")


def main() -> None:
    import pyarrow.parquet as pq
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    print(f"reading {a.src}", file=sys.stderr)
    files = sorted(Path(a.src).glob("*.parquet")) if Path(a.src).is_dir() else [Path(a.src)]

    def frames():
        for n, f in enumerate(files, 1):
            t = pq.read_table(f, columns=["StateName", "DistrictName", "Crop", "QueryType", "_Year", "_Month"]).to_pandas()
            if n % 100 == 0:
                print(f"  {n}/{len(files)}", file=sys.stderr, flush=True)
            yield t.rename(columns={"_Year": "year", "_Month": "month"})

    tabs = count_frames(frames())
    total = sum(tabs["month"].values())
    years = sorted({k[2] for k in tabs["month"]})
    out = {"source": public_source(years, len(files)),       # shown to officers: no internal paths
           "note": f"Real call counts (every raw call, no cleaning, no de-duplication). The archive holds "
                   f"{total:,} rows; its own summary claims 17,510,104, so some calls may be missing.",
           "tables": {"month": ["state", "district", "year", "month", "calls"],
                      "crop": ["state", "district", "year", "crop", "calls"],
                      "query_type": ["state", "district", "year", "query_type", "calls"]},
           "total_calls": total, "created": date.today().isoformat(),
           **{name: sorted([*k, n] for k, n in c.items()) for name, c in tabs.items()}}
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    rows = out["month"] + out["crop"] + out["query_type"]
    print(f"{len(rows)} rows, {total} calls -> {a.out}")


if __name__ == "__main__":
    main()
