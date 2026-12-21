import json
import sys
import tempfile
from pathlib import Path

BASE = Path.home() / "projects"
for name in (
    "tsv-clean-kit",
    "csv-profiler-cli",
    "sql-reconcile-lab",
    "pivot-kpi-cli",
    "sheet-brief-cli",
    "query-catalog-cli",
):
    sys.path.insert(0, str(BASE / name))

import cleaner, profiler, reconcile, kpi, brief, catalog


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        raw = t / "raw_sales.csv"
        raw.write_text("SKU,Rev\n A1 , 80 \n A1 , 80 \n B2 , 20 \n", encoding="utf-8")
        clean_csv = t / "clean_sales.csv"
        c_res = cleaner.clean_csv(raw, clean_csv, dedup=True)
        prof = profiler.profile_csv(clean_csv)

        prev = [{"sku": "A1", "rev": "70"}, {"sku": "B2", "rev": "20"}]
        curr = [{"sku": "A1", "rev": "80"}, {"sku": "B2", "rev": "20"}]
        rec = reconcile.reconcile_records(prev, curr, "sku", "rev", tol=0.0)

        pareto = kpi.pareto_table(
            [{"sku": "A1", "rev": 80}, {"sku": "B2", "rev": 20}], "sku", "rev"
        )
        md_out = t / "brief.md"
        brief.build_brief(
            "Daily Analyst Check",
            "Clean + Reconcile OK",
            ["Dedup active"],
            [clean_csv],
            md_out,
        )

        cat = catalog.QueryCatalog(t / "queries.json")
        cat.register("top_sku", "SELECT sku, SUM(rev) FROM sales GROUP BY 1", owner="putra")

        print(
            json.dumps(
                {
                    "status": "OK",
                    "clean_rows": c_res["rows"],
                    "cols": prof["col_count"],
                    "mismatches": len(rec["mismatches"]),
                    "top_pareto_cum_pct": pareto[0]["cum_pct"],
                    "brief_exists": md_out.exists(),
                    "catalog_ok": cat.get("top_sku") is not None,
                }
            )
        )


if __name__ == "__main__":
    main()
