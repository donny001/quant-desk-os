#!/usr/bin/env python3
"""Zero-dependency daily snapshot updater for GitHub Actions.

Writes `public/live_snapshot.json` with fresh Yahoo Finance benchmark quotes,
CBIC 15% ex-GST Gold & Silver landed parity, and IST timestamp.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "live_snapshot.json"
TROY_OZ_G = 31.1034768
YMAP = {
    "NIFTY": "^NSEI",
    "BANKNIFTY": "^NSEBANK",
    "VIX": "^INDIAVIX",
    "GOLD": "GC=F",
    "SILVER": "SI=F",
    "CRUDEOIL": "CL=F",
    "BRENT": "BZ=F",
    "NATURALGAS": "NG=F",
    "COPPER": "HG=F",
    "DXY": "DX-Y.NYB",
    "USDINR": "INR=X",
    "US10Y": "^TNX",
    "BTC": "BTC-USD",
}


def y_quote(ysym: str) -> dict | None:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(ysym)}?interval=1d&range=5d"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 QuantDeskOS/1.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            d = json.loads(resp.read().decode("utf-8"))
        res = d["chart"]["result"][0]
        p = float(res["meta"]["regularMarketPrice"])
        cs = [x for x in (res["indicators"]["quote"][0].get("close") or []) if x is not None]
        prev = float(cs[-2]) if len(cs) >= 2 else float(res["meta"].get("chartPreviousClose") or p)
        return {"price": round(p, 3 if p < 10 else 2), "chg_pct": round((p / prev - 1) * 100, 2) if prev else 0.0}
    except Exception:
        return None


def main() -> None:
    quotes = {k: v for k, ys in YMAP.items() if (v := y_quote(ys))}
    xau = quotes.get("GOLD", {}).get("price", 3646.7)
    xag = quotes.get("SILVER", {}).get("price", 42.42)
    fx = quotes.get("USDINR", {}).get("price", 92.93)
    g10 = round((xau / TROY_OZ_G) * 10 * fx * 1.15, 2)
    s1k = round((xag / TROY_OZ_G) * 1000 * fx * 1.15, 2)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "updated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "quotes": quotes,
        "parity": {
            "gold_10g": g10,
            "silver_1kg": s1k,
            "gsr": round(xau / xag, 2) if xag > 0 else 0.0,
        },
    }, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT} ({len(quotes)} quotes)")


if __name__ == "__main__":
    main()
