"""Small server-side IPO Guru client and response normalization."""
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import json
from pathlib import Path
from urllib.request import Request, urlopen

import streamlit as st

URL = "https://www.ipoguru.in/api/v2/ipos?type=mainboard"
IST = ZoneInfo("Asia/Kolkata")
CACHE_PATH = Path(".ipo_cache.json")


def refresh_slot():
    now = datetime.now(IST)
    hour = 14 if now.hour >= 14 else 10 if now.hour >= 10 else 0
    return f"{now:%Y-%m-%d}-{hour}"


@st.cache_data(show_spinner="Loading Mainboard IPOs from IPO Guru…")
def fetch_ipos(key, slot):
    request = Request(URL, headers={"X-API-KEY": key, "Accept": "application/json"})
    with urlopen(request, timeout=15) as response:
        payload = json.load(response)
    if not payload.get("success") or not isinstance(payload.get("data"), list):
        raise ValueError("IPO Guru returned an unexpected response")
    result = {
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "plan": payload.get("plan"),
        "data": [item for item in payload["data"] if item.get("type", "").lower() == "mainboard"],
    }
    try:
        CACHE_PATH.write_text(json.dumps(result), encoding="utf-8")
    except OSError:
        pass
    return result


def load_live_data():
    key = st.secrets.get("IPOGURU_API_KEY", "")
    if not key:
        return None, "API key missing from Streamlit Secrets"
    try:
        return fetch_ipos(key, refresh_slot()), None
    except Exception:
        if CACHE_PATH.exists():
            try:
                return json.loads(CACHE_PATH.read_text(encoding="utf-8")), "Showing the last saved API response"
            except (OSError, ValueError):
                pass
        return None, "IPO Guru could not be reached. Check the key and try again later."


def number(value):
    try:
        return float(str(value).replace(",", "")) if value is not None else None
    except ValueError:
        return None


def normalize(item):
    status = "Listed" if item.get("is_listed") else item.get("status", "Upcoming").title()
    return {
        "name": item.get("display_name") or item.get("name") or "Unnamed IPO",
        "sector": item.get("sector") or "Sector unavailable",
        "opening": item.get("open_date"), "closing": item.get("close_date"),
        "listed": item.get("listing_date"), "low": number(item.get("price_min")),
        "high": number(item.get("price_max")), "lot": item.get("lot_size"),
        "size": number(item.get("issue_size")), "status": status,
        "subs": [None, None, None, number(item.get("subscription_total"))],
        "url": item.get("web_url"),
    }
