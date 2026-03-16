import pytest
import requests
from api import _to_yyyy_mm_dd
from api import fetch_rates


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("Tue, 03 Mar 2026 00:02:31 +0000", "2026-03-03"),
        ("Wed, 31 Dec 2025 23:59:59 +0000", "2025-12-31"),
        ("Mon, 01 Jan 2024 08:00:00 +0000", "2024-01-01"),
    ],
)
def test_to_yyyy_mm_dd(raw, expected):
    result = _to_yyyy_mm_dd(raw)
    assert result == expected

def test_to_yyyy_mm_dd_invalid_input():
    with pytest.raises(ValueError):
        _to_yyyy_mm_dd("hello")

def test_fetch_rates_success(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "result":"success",
                "base_code":"USD",
                "time_last_update_utc":"Tue, 03 Mar 2026 00:02:31 +0000",
                "rates":{"TRY": 31.2, "EUR": 0.92}
            }

    called = {}    
    def fake_get(*args, **kwargs):
        called["url"] = args
        called["T.O"] = kwargs
        return FakeResponse()
    
    monkeypatch.setattr("api.requests.get", fake_get)
    result = fetch_rates("USD")
    assert result["base"] == "USD"
    assert result["date"] == "2026-03-03"
    assert result["rates"]["TRY"] == 31.2
    assert result["source"] == "open.er-api.com"
    assert called["url"][0] == "https://open.er-api.com/v6/latest/USD"
    assert called["T.O"]["timeout"] == 10

def test_fetch_rates_result_error(monkeypatch):
    class FakeResponse:
        def  raise_for_status(self):
            pass

        def json(self):
            return {
                "result": "error"
            }
        
    def fake_get(*args, **kwargs):
        return FakeResponse()
    
    monkeypatch.setattr("api.requests.get", fake_get)
    with pytest.raises(ValueError, match="API error"):
        fetch_rates(base_currency = "USD")


def test_fetch_rates_status_error(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            raise requests.HTTPError("boom")
        
        def json(self):
            raise AssertionError("json() should not be called")
    
    def fake_get(*args, **kwargs):
        return FakeResponse()
    
    monkeypatch.setattr("api.requests.get", fake_get)
    with pytest.raises(requests.HTTPError):
        fetch_rates(base_currency = "USD")


def test_fetch_rates_missing_rates(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            pass
        
        def json(self):
            return {
            "result": "success",
            "base_code": "USD",
            "time_last_update_utc": "Tue, 03 Mar 2026 00:02:31 +0000"
            }
    
    def fake_get(*args, **kwargs):
        return FakeResponse()
    
    monkeypatch.setattr("api.requests.get", fake_get)
    with pytest.raises(KeyError, match = "rates"):
        fetch_rates(base_currency = "USD")

