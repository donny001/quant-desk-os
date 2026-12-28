import { computeParity, fetchAllQuotes, fetchGoogleNews, jsonResp, marketClocks } from "./lib/market.mjs";

export const config = { path: "/api/agents" };

export default async () => {
  const [quotes, macroNews, goldNews] = await Promise.all([
    fetchAllQuotes("NIFTY"),
    fetchGoogleNews("MACRO"),
    fetchGoogleNews("GOLD"),
  ]);
  const parity = computeParity(quotes);
  const clocks = marketClocks();
  const nChg = quotes.NIFTY?.chg_pct ?? 0;
  const vix = quotes.VIX?.price ?? 0;
  const dxyChg = quotes.DXY?.chg_pct ?? 0;
  const us10y = quotes.US10Y?.price ?? 0;
  const xauChg = quotes.GOLD?.chg_pct ?? 0;

  const riskOff = nChg < -0.5 || vix >= 15 || us10y >= 5.0;
  const researchVerdict = riskOff
    ? "CAUTIOUS / RISK-OFF TAPE (Selectivity Required)"
    : nChg > 0.4
      ? "CONSTRUCTIVE / RISK-ON TAPE"
      : "BALANCED / RANGE REGIME";

  return jsonResp({
    ok: true,
    mode: "NETLIFY_LIVE_AGENTS",
    ts_utc: new Date().toISOString(),
    clocks,
    parity,
    research: {
      name: "Research Agent (Live)",
      verdict: researchVerdict,
      findings: [
        `NIFTY ${quotes.NIFTY ? `${quotes.NIFTY.price} (${nChg >= 0 ? "+" : ""}${nChg}%)` : "unavailable"} · India VIX ${vix || "—"}.`,
        `GOLD $${quotes.GOLD?.price ?? "—"} (${xauChg >= 0 ? "+" : ""}${xauChg}%) → CBIC 15% parity ₹${Math.round(parity.gold_10g).toLocaleString("en-IN")}/10g · GSR ${parity.gsr}.`,
        `DXY ${quotes.DXY?.price ?? "—"} (${dxyChg >= 0 ? "+" : ""}${dxyChg}%) · US 10Y ${us10y || "—"}% · USD/INR ₹${quotes.USDINR?.price ?? "—"}.`,
        `Macro News Tilt: ${macroNews.overall_tilt} (${macroNews.up_count}↑ / ${macroNews.down_count}↓) · Gold News Tilt: ${goldNews.overall_tilt}.`,
      ],
    },
    analysis: {
      name: "Analysis & Risk Agent (Live)",
      verdict: riskOff ? "DEFENSIVE SIZING · 0.5% MAX / PAPER" : "STANDARD PAPER GATE (0/50)",
      findings: [
        "Hard cap: ≤1.5% (₹1,500 on ₹1L ref capital); Simons safe default 0.5% (₹500).",
        "2026 V2 6-check regime decay (59.5% win, PF 0.96) keeps Quarter-Kelly at 0.00% until 50 closed forward trades.",
        "MCX guardrails: avoid 9:00–9:30 AM IB lockout, trim T-15 min before US data, flatten intraday by 11:15 PM IST.",
        `Live market status: NSE ${clocks.nse_label} · MCX ${clocks.mcx_label}.`,
      ],
    },
    chart: {
      name: "Chart Agent (Client Quant Studio)",
      verdict: "LIVE IN-BROWSER ENGINE ACTIVE",
      disclaimer: "Standalone candles average ~51–52% (coin flip) across 259,147 NSE stock-days. Use ✦ Quant Studio for causal backtest loops and hard 3-ATR SL-L placement.",
    },
  }, 60);
};
