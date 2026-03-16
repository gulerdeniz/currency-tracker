from __future__ import annotations

from datetime import datetime, timezone
import requests


def _to_yyyy_mm_dd(time_last_update_utc: str) -> str:
    # Example: "Tue, 03 Mar 2026 00:02:31 +0000"
    dt = datetime.strptime(time_last_update_utc, "%a, %d %b %Y %H:%M:%S %z")
    return dt.strftime("%Y-%m-%d")


def fetch_rates(base_currency: str = "TRY") -> dict:
    url = f"https://open.er-api.com/v6/latest/{base_currency}"
    
    response = requests.get(url, timeout=10)
    response.raise_for_status()

    data = response.json()

    if data.get("result") != "success":
        raise ValueError(f"API error")
    
    date = _to_yyyy_mm_dd(data["time_last_update_utc"])

    return {
        "date": date,
        "base": data["base_code"],
        "rates": data["rates"],
        "source": "open.er-api.com"
    }
