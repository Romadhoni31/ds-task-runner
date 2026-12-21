import json
import sqlite3
import sys
import tempfile
from pathlib import Path

BASE = Path.home() / "projects"

sys.path.insert(0, str(BASE / "parquet-lite-lab"))
sys.path.insert(0, str(BASE / "drift-sentinel-lab"))
sys.path.insert(0, str(BASE / "sqlite-etl-runner"))
sys.path.insert(0, str(BASE / "vega-report-cli"))

import converter
import sentinel
import etl
import report


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)

        csv_file = tmp_path / "batch_v2.csv"
        csv_file.write_text("id,val\n1,10\n2,20\n3,30\n", encoding="utf-8")
        gz_out = tmp_path / "out" / "batch_v2.jsonl.gz"
        conv_res = converter.csv_to_jsonl_gz(csv_file, gz_out, chunk_size=2)
        assert conv_res["rows"] == 3, f"Unexpected rows: {conv_res}"

        baseline = [{"val": 10.0}, {"val": 12.0}]
        current = [{"val": 15.0}, {"val": 25.0}]
        drift = sentinel.compare_batches(baseline, current)
        assert "numeric_deltas" in drift and "val" in drift["numeric_deltas"]

        src_db = tmp_path / "src.db"
        runs_db = tmp_path / "runs.db"
        with sqlite3.connect(src_db) as conn:
            conn.execute("CREATE TABLE metrics (val REAL)")
            conn.executemany("INSERT INTO metrics VALUES (?)", [(10.0,), (20.0,), (30.0,)])
        etl_res = etl.run_sql_and_track(
            src_db,
            "SELECT AVG(val) AS avg_val FROM metrics",
            runs_db,
            "smoke_v0_2_0",
        )
        assert etl_res["rows"] == 1

        html_out = tmp_path / "report" / "index.html"
        report.render_html_report(
            {
                "title": "Wave-2 Smoke Pipeline",
                "rows_converted": conv_res["rows"],
                "val_delta": drift["numeric_deltas"]["val"]["delta"],
                "run_id": etl_res["run_id"],
            },
            html_out,
        )
        html_text = html_out.read_text(encoding="utf-8")
        assert "Wave-2 Smoke Pipeline" in html_text

        print(json.dumps({
            "status": "OK",
            "converter_rows": conv_res["rows"],
            "val_delta": drift["numeric_deltas"]["val"]["delta"],
            "run_id": etl_res["run_id"],
            "html_bytes": html_out.stat().st_size,
        }))


if __name__ == "__main__":
    main()
