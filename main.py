from __future__ import annotations
import logging
import pandas as pd

from api import fetch_rates
from database import get_conn, init_db, upsert_many, load_rates_dataframe
from transform import prepare_rows
from reporting import Report

def main(base_currency:str) -> None:
    logging.debug("Fetching rates for base=%s", base_currency)

    payload = fetch_rates(base_currency)
    date = payload["date"]
    base = payload["base"]

    rows = prepare_rows(payload)
    conn = get_conn()
    try:
        init_db(conn)

        
        upsert_many(conn, rows)

        logging.info("Saved %d rates for %s (base=%s)", len(rows), date, base)
        
        df = load_rates_dataframe(conn, date, base)
        report = Report()
        report.create_report_file(df, date, base)

    finally:
        conn.close()

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Currency Tracker")

    parser.add_argument(
        "--base",
        type=str,
        default="TRY",
        help="Base currency code (default: TRY)"
    )

    parser.add_argument(
        "--log-level",
        default="INFO",
        help="Logging level: DEBUG, INFO, WARNING, ERROR"
    )

    args = parser.parse_args()
    
    logging.basicConfig(    
        level=getattr(logging, args.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(message)s",
    )
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    main(args.base.upper())
        