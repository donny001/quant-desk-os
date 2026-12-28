import { cleanSym, computeParity, fetchAllQuotes, jsonResp, marketClocks } from "./lib/market.mjs";

export const config = { path: "/api/live" };

export default async (req) => {
  const url = new URL(req.url);
  const sym = cleanSym(url.searchParams.get("sym"), "NIFTY");
  const quotes = await fetchAllQuotes(sym);
  const parity = computeParity(quotes);
  const clocks = marketClocks();

  const niftyChg = quotes.NIFTY?.chg_pct ?? 0;
  const vix = quotes.VIX?.price ?? 0;
  const xau = quotes.GOLD?.price ?? 0;
  const fx = quotes.USDINR?.price ?? 0;
  const act = quotes.ACTIVE;

  let status = "LIVE · WEB BACKEND";
  let summary = "";
  if (sym === "GOLD") {
    status = "LIVE · BULLION PARITY";
    summary = `Live XAU $${xau.toFixed(1)} × USD/INR ${fx.toFixed(2)} → CBIC 15% landed parity ₹${Math.round(parity.gold_10g).toLocaleString("en-IN")}/10g (GSR ${parity.gsr}). Final safe non-tender day for Dec 2026 GOLDTEN/GOLDPETAL is Mon Dec 28.`;
  } else if (sym === "SILVER") {
    status = "LIVE · HIGH BETA";
    summary = `Live XAG $${(quotes.SILVER?.price ?? 0).toFixed(2)} → CBIC 15% parity ₹${Math.round(parity.silver_1kg).toLocaleString("en-IN")}/1kg (₹${Math.round(parity.silver_100g).toLocaleString("en-IN")}/100g, GSR ${parity.gsr}).`;
  } else if (act) {
    status = act.chg_pct >= 0 ? "LIVE · GREEN TAPE" : "LIVE · RED TAPE";
    summary = `[Netlify Serverless] ${sym} @ ${act.currency === "INR" ? "₹" : "$"}${act.price} (${act.chg_pct >= 0 ? "+" : ""}${act.chg_pct}%) · NIFTY ${niftyChg >= 0 ? "+" : ""}${niftyChg}% · VIX ${vix || "—"} · USD/INR ${fx || "—"}. Always size at 0.5% Simons default (2026 V2 Q-Kelly = 0%).`;
  } else {
    summary = `[Netlify Serverless] Live macro stream active · NIFTY ${niftyChg >= 0 ? "+" : ""}${niftyChg}% · GOLD $${xau || "—"} · GSR ${parity.gsr} · USD/INR ${fx || "—"}.`;
  }

  return jsonResp({
    ok: true,
    mode: "NETLIFY_SERVERLESS",
    sym,
    clock: clocks,
    clocks,
    quotes,
    parity,
    expert: { sym, status, summary, live_price: act?.price ?? null },
    ts_utc: new Date().toISOString(),
  }, 15);
};
