"""Build the World Cup database in DuckDB: load the model tables, create the analysis views and run the data quality checks.
The build stops if a blocking check fails."""
from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "worldcup.duckdb"
SQL = ROOT / "sql"

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("build")


def main() -> int:
    os.chdir(ROOT)
    DB.unlink(missing_ok=True)
    con = duckdb.connect(str(DB))
    for name in ("01_create_schema.sql", "02_load_model.sql", "03_analysis_views.sql"):
        con.execute((SQL / name).read_text())
    failed = 0
    for level, check, issues in con.execute((SQL / "04_data_quality_checks.sql").read_text()).fetchall():
        log.info("%-8s %-80s %s", level, check, issues)
        failed += level == "Blocking" and bool(issues)
    con.close()
    if failed:
        log.error("%s blocking check(s) failed", failed)
        return 1
    log.info("database written to %s", DB.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
