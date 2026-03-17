def prepare_rows(payload: dict) -> list[tuple[str, str, str, float, str]]:
    date = payload["date"]
    base = payload["base"]
    rates = payload["rates"]
    source = payload["source"]
    rows = [
        (date, base, target, float(rate), source)
        for target, rate in rates.items()
    ]
    
    return rows
