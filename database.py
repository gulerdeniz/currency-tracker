from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable, Optional, Tuple
import pandas as pd

DB_PATH = Path(__file__).with_name("rates.db")
def get_conn(db_path: Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS fx_rates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            base_currency TEXT NOT NULL,
            target_currency TEXT NOT NULL,
            rate REAL NOT NULL,
            source TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            updated_at TEXT NOT NULL DEFAULT (datetime('now')),
            UNIQUE(date, base_currency, target_currency)
        );
        """
    )

    conn.execute(
        """
        CREATE TRIGGER IF NOT EXISTS trg_fx_rates_updated_at
        AFTER UPDATE ON fx_rates    
        FOR EACH ROW
        BEGIN
            UPDATE fx_rates
            SET updated_at = datetime('now')
            WHERE id = NEW.id;
        END;
        """
    )

    conn.commit()
def upsert_rate(conn: sqlite3.Connection, *,date:str, base_currency:str, target_currency:str, rate:float, source:str) -> None:
    conn.execute(
        """
        INSERT INTO fx_rates (date, base_currency, target_currency, rate, source)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(date, base_currency, target_currency)
        DO UPDATE SET
            rate = excluded.rate,
            source = excluded.source;
        """,
        (date, base_currency, target_currency, rate, source),
    )
    conn.commit()

    
def upsert_many(conn: sqlite3.Connection, rows: Iterable[Tuple[str, str, str, float, str]]) -> None:
    conn.executemany(
        """
        INSERT INTO fx_rates (date, base_currency, target_currency, rate, source)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(date, base_currency, target_currency)
        DO UPDATE SET
            rate = excluded.rate,
            source = excluded.source;
        """,
        list(rows),
    )
    conn.commit()


def latest_for_date(conn: sqlite3.Connection, *, date: str, base_currency: str) -> list[Tuple]:
    cur = conn.execute(
        """
        SELECT date, base_currency, target_currency, rate, source, updated_at
        FROM fx_rates
        WHERE date = ? AND base_currency = ?
        ORDER BY target_currency ASC;
        """,
        (date, base_currency),
    )
    return cur.fetchall()


def load_rates_dataframe(conn: sqlite3.Connection, date: str, base: str) -> pd.DataFrame:
    df= pd.read_sql_query(
            """
            SELECT date, base_currency, target_currency, rate
            FROM fx_rates
            WHERE date = ? AND base_currency = ?
            ORDER BY target_currency
            """,
            conn,
            params=(date, base),
        )
    return df 