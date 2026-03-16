from __future__ import annotations
import logging
import pandas as pd

from api import fetch_rates
from database import get_conn, init_db, upsert_many

def main(base_currency:str) -> None:
    logging.debug("Fetching rates for base=%s", base_currency)

    payload = fetch_rates(base_currency)
    date = payload["date"]
    base = payload["base"]
    rates= payload["rates"]
    source = payload["source"]

    conn = get_conn()
    try:
        init_db(conn)

        rows = [(date, base, target, float(rate), source) for target, rate in rates.items()]
        upsert_many(conn, rows)

        logging.info("Saved %d rates for %s (base=%s)", len(rows), date, base)
        
        df = pd.read_sql_query(
            """
            SELECT date, base_currency, target_currency, rate
            FROM fx_rates
            WHERE date = ? AND base_currency = ?
            ORDER BY target_currency
            """,
            conn,
            params=(date, base),
        )
            #USD          =         TRY -> rate = 1/50  ---> 1 USD = 50  1 / 1/50 ->> 1* 50  =50
        df["base_per_1"] = 1 / df["rate"]
        top10 = df.sort_values("base_per_1",ascending=False).head(10)
        print(top10.to_string())

        bot10 = df.sort_values("base_per_1",ascending=True).head(10)
        print(bot10.to_string())

        report_name = f"report_{date}_{base}.xlsx"
        with pd.ExcelWriter(report_name) as writer:
            top10.to_excel(writer, sheet_name="Top10_BasePer1", index=False)
            bot10.to_excel(writer, sheet_name="Bot10_BasePer1", index=False)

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
        