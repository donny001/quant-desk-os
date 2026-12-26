#!/usr/bin/env python3
"""Desk OS Commodity Pro — Real-Time SSE Streaming Server (127.0.0.1:8835).

Tracks MCX-mapped global benchmarks (Gold, Silver, WTI/Brent Crude, Natural Gas, Copper,
DXY, USD/INR, US 10Y) with zero paid APIs, zero secrets, zero order execution.
"""
from __future__ import annotations

import datetime as dt
import http.server
import json
import pathlib
import re
import sqlite3
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent
LIVE_DIR = ROOT / "data" / "live"
DB_PATH = ROOT / "data" / "commodity_research.db"
HOST, PORT = "127.0.0.1", 8835
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
TROY_OZ_G = 31.1034768

YMAP = {
    "GOLD": "GC=F", "SILVER": "SI=F", "CRUDEOIL": "CL=F",
    "BRENT": "BZ=F", "NATURALGAS": "NG=F", "COPPER": "HG=F",
    "DXY": "DX-Y.NYB", "USDINR": "INR=X", "US10Y": "^TNX",
}
NEWS_Q = {
    "GOLD": "MCX gold OR XAU USD price India forecast",
    "SILVER": "MCX silver OR XAG USD price India forecast",
    "CRUDEOIL": "crude oil price MCX Brent WTI OPEC forecast",
    "NATURALGAS": "natural gas price MCX Henry Hub forecast",
    "COPPER": "copper price MCX LME China demand forecast",
    "DXY": "US dollar index DXY Fed yields gold impact",
}
BULL = {"surge", "rally", "jump", "gain", "buy", "record", "inflow", "rebound", "boost", "rise", "strong", "deficit", "bid"}
BEAR = {"fall", "drop", "plunge", "slump", "sell", "cut", "outflow", "weak", "crash", "glut", "hike", "pressure", "decline", "warn"}


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as con:
        con.execute("CREATE TABLE IF NOT EXISTS comm_news (sym TEXT PRIMARY KEY, ts REAL, payload TEXT)")
        con.commit()


def tilt(title: str) -> str:
    t = title.lower()
    b, s = sum(w in t for w in BULL), sum(w in t for w in BEAR)
    return "UP" if b > s else ("DOWN" if s > b else "NEUTRAL")


def mcx_clock() -> dict:
    now = dt.datetime.now(IST)
    wd, hm = now.weekday(), now.hour * 100 + now.minute
    is_hol = now.date() == dt.date(2026, 12, 25)
    open_now = wd < 5 and not is_hol and 900 <= hm <= 2330
    ib_lock = open_now and 900 <= hm < 930
    trim_gate = open_now and (1845 <= hm <= 1905 or 1945 <= hm <= 2005)
    return {
        "ist": now.strftime("%a %d %b · %H:%M:%S IST"),
        "mcx_open": open_now,
        "gate": "IB LOCKOUT (FLAT)" if ib_lock else ("US DATA T-15M TRIM" if trim_gate else ("MCX OPEN · LIVE" if open_now else "MCX CLOSED (Mon 09:00)")),
    }


def get_news(sym: str) -> dict:
    sym = re.sub(r"[^A-Z0-9]", "", sym.upper()) or "GOLD"
    now = time.time()
    with sqlite3.connect(DB_PATH) as con:
        row = con.execute("SELECT ts, payload FROM comm_news WHERE sym=?", (sym,)).fetchone()
        if row and now - row[0] < 900:
            d = json.loads(row[1]); d["cache"] = "HIT"; return d
    q = NEWS_Q.get(sym, NEWS_Q["GOLD"])
    items = []
    try:
        req = urllib.request.Request("https://news.google.com/rss/search?q=" + urllib.parse.quote(q) + "&hl=en-IN&gl=IN&ceid=IN:en", headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            root = ET.fromstring(resp.read())
        for it in root.findall(".//item")[:10]:
            title = (it.findtext("title") or "").strip()
            se = it.find("source")
            items.append({"title": title, "source": (se.text or "News").strip() if se is not None else "News", "pub": (it.findtext("pubDate") or "").strip(), "link": (it.findtext("link") or "").strip(), "tilt": tilt(title)})
    except Exception:
        sp = LIVE_DIR / "commodity_news.json"
        if sp.exists():
            seed = json.loads(sp.read_text(encoding="utf-8"))
            for it in seed.get(sym, seed.get("GOLD", [])):
                items.append({**it, "tilt": tilt(it.get("title", ""))})
    up_n = sum(x["tilt"] == "UP" for x in items)
    dn_n = sum(x["tilt"] == "DOWN" for x in items)
    payload = {
        "sym": sym, "up_count": up_n, "down_count": dn_n, "neutral_count": len(items) - up_n - dn_n,
        "overall_tilt": "BULLISH TILT" if up_n > dn_n else ("BEARISH TILT" if dn_n > up_n else "MIXED / NEUTRAL"),
        "items": items, "cache": "LIVE_FRESH",
    }
    with sqlite3.connect(DB_PATH) as con:
        con.execute("REPLACE INTO comm_news(sym, ts, payload) VALUES (?,?,?)", (sym, now, json.dumps(payload)))
        con.commit()
    return payload


def y_quote(ysym: str) -> dict | None:
    try:
        req = urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(ysym)}?interval=1d&range=5d", headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=6) as resp:
            res = json.loads(resp.read().decode("utf-8"))["chart"]["result"][0]
        p = float(res["meta"]["regularMarketPrice"])
        cs = [x for x in (res["indicators"]["quote"][0].get("close") or []) if x is not None]
        prev = float(cs[-2]) if len(cs) >= 2 else float(res["meta"].get("chartPreviousClose") or p)
        return {"price": round(p, 3), "chg_pct": round((p / prev - 1) * 100, 2) if prev else 0.0}
    except Exception:
        return None


def live_bundle(sym: str) -> dict:
    q = {k: v for k, ys in YMAP.items() if (v := y_quote(ys))}
    xau = q.get("GOLD", {}).get("price", 3646.7)
    xag = q.get("SILVER", {}).get("price", 42.42)
    fx = q.get("USDINR", {}).get("price", 92.93)
    wti = q.get("CRUDEOIL", {}).get("price", 80.93)
    ng = q.get("NATURALGAS", {}).get("price", 3.44)
    cu = q.get("COPPER", {}).get("price", 5.45)
    g10 = round((xau / TROY_OZ_G) * 10 * fx * 1.15, 2)
    s1k = round((xag / TROY_OZ_G) * 1000 * fx * 1.15, 2)
    return {
        "clock": mcx_clock(),
        "quotes": q,
        "parity": {
            "gold_10g": g10, "gold_1g": round(g10 / 10, 2),
            "silver_1kg": s1k, "silver_100g": round(s1k / 10, 2),
            "gsr": round(xau / xag, 2) if xag > 0 else 0.0,
            "crude_inr_bbl": round(wti * fx, 0),
            "natgas_inr_mmbtu": round(ng * fx, 1),
            "copper_inr_kg": round(cu * 2.20462 * fx, 1),
        },
        "sym": sym,
    }


class Handler(http.server.BaseHTTPRequestHandler):
    def _json(self, d: dict, code: int = 200) -> None:
        raw = json.dumps(d).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        u = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(u.query)
        sym = re.sub(r"[^A-Z0-9]", "", ((qs.get("sym") or ["GOLD"])[0]).upper()) or "GOLD"
        if u.path == "/api/health":
            self._json({"ok": True, "server": "MCX Commodity Desk 1.1 (LuxAlgo Connected)", "clock": mcx_clock(), "vela_alerts": (ROOT / "data" / "vela_alerts.jsonl").exists()}); return
        if u.path == "/api/luxalgo":
            ep = LIVE_DIR / "luxalgo_edge_live.json"
            data = json.loads(ep.read_text(encoding="utf-8")) if ep.exists() else {}
            ap = ROOT / "data" / "vela_alerts.jsonl"
            alerts = []
            if ap.exists():
                for line in ap.read_text(encoding="utf-8", errors="replace").splitlines()[-10:]:
                    try:
                        alerts.append(json.loads(line))
                    except Exception:
                        pass
            data["recent_vela_alerts"] = list(reversed(alerts))
            self._json(data); return
        if u.path == "/api/news":
            self._json(get_news(sym)); return
        if u.path == "/api/live":
            self._json(live_bundle(sym)); return
        if u.path == "/api/stream":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            try:
                for _ in range(120):
                    self.wfile.write(f"data: {json.dumps(live_bundle(sym))}\n\n".encode("utf-8"))
                    self.wfile.flush()
                    time.sleep(15)
            except (BrokenPipeError, ConnectionResetError, OSError):
                return
            return
        fp = ROOT / "commodity_desk.html"
        if u.path in ("/", "", "/commodity_desk.html") and fp.exists():
            raw = fp.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw); return
        self._json({"error": "Not found"}, 404)

    def log_message(self, *args) -> None:
        return


def main() -> None:
    init_db()
    print(f"MCX Commodity Desk 1.0 listening on http://{HOST}:{PORT}/ (SSE 15s + SQLite News)")
    http.server.ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
