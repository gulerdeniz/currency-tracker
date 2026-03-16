import sqlite3
from database import init_db, upsert_many

def test_init_db_creates_fx_rates_table():
    conn = sqlite3.connect(":memory:")

    init_db(conn)

    cursor = conn.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table' AND name = 'fx_rates'  
        """
    )

    row = cursor.fetchone()

    assert row is not None

def test_upsert_many_inserts_row():
    conn = sqlite3.connect(":memory:")
    init_db(conn)

    rows = [
        ("2026-03-03", "USD", "TRY", 31.2, "open.er-api.com")
    ]

    upsert_many(conn, rows)

    cursor = conn.execute("SELECT COUNT(*) FROM fx_rates")
    count = cursor.fetchone()[0]
    assert count == 1

def test_upsert_many_updates_existing_row_on_conflict():
    conn = sqlite3.connect(":memory:")
    init_db(conn)

    first_rows = [
        ("2026-03-03", "USD", "TRY", 31.2, "open.er-api.com"),
    ]
    upsert_many(conn, first_rows)

    second_rows = [
        ("2026-03-03", "USD", "TRY", 32, "open.er-api.com"),
    ]
    upsert_many(conn, second_rows)

    count_cursor = conn.execute("SELECT COUNT(*) FROM fx_rates")
    count = count_cursor.fetchone()[0]

    value_cursor = conn.execute(
        """
        SELECT rate
        FROM fx_rates
        WHERE date = ? AND base = ? AND currency = ?
        """,
        ("2026-03-03", "USD", "TRY"),
    )
    rate = value_cursor.fetchone()[0]

    assert count == 1
    assert rate == 32.0

def test_upsert_many_inserts_multiple_rows():
    conn = sqlite3.connect(":memory:")
    init_db(conn)

    rows = [
        ("2026-03-03", "USD", "TRY", 31.2, "open.er-api.com"),
        ("2026-03-03", "USD", "EUR", 0.92, "open.er-api.com"),
        ("2026-03-03", "USD", "GBP", 0.78, "open.er-api.com"),
    ]

    upsert_many(conn, rows)

    cursor = conn.execute("SELECT COUNT(*) FROM fx_rates")
    count = cursor.fetchone()[0]

    assert count == 3

def test_upsert_many_with_empty_rows_does_nothing():
    conn = sqlite3.connect(":memory:")
    init_db(conn)

    upsert_many(conn, [])

    cursor = conn.execute("SELECT COUNT(*) FROM fx_rates")
    count = cursor.fetchone()[0]

    assert count == 0