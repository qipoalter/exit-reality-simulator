#!/usr/bin/env python3
"""Exit Reality Simulator server: static page + CoinGecko proxy. Key from env only."""
import json, os, re, urllib.request, urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
ROOT = os.path.dirname(os.path.abspath(__file__))
KEY = os.environ.get("COINGECKO_API_KEY", "")
def cg(path):
    req = urllib.request.Request("https://pro-api.coingecko.com/api/v3" + path,
        headers={"x-cg-pro-api-key": KEY, "accept": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)
def parse_volume24(attrs):
    """24h USD volume from CoinGecko token attributes, or None if not
    reported/invalid — the UI must not invent a volume flag from missing data."""
    vol = attrs.get("volume_usd")
    raw = vol.get("h24") if isinstance(vol, dict) else None
    try:
        v = float(raw)
    except (TypeError, ValueError):
        return None
    return v if v >= 0 else None
def token_payload(addr):
    d = cg(f"/onchain/networks/solana/tokens/{urllib.parse.quote(addr)}?include=top_pools")
    a = d["data"]["attributes"]
    pools = []
    for p in d.get("included", []):
        try:
            reserve = float(p["attributes"]["reserve_in_usd"])
        except (KeyError, TypeError, ValueError):
            continue
        if reserve > 0:
            pools.append([p["attributes"].get("name", "pool"), reserve])
    if not pools: raise ValueError("no pools with reserve data")
    try:
        price = float(a["price_usd"])
    except (KeyError, TypeError, ValueError):
        price = None
    if price is not None and price <= 0: price = None
    return {"name": a.get("name"), "symbol": (a.get("symbol") or "").upper() or None,
            "address": a.get("address"), "price": price, "pools": pools,
            "volume24": parse_volume24(a),
            "note": "Live CoinGecko data. Deepest pool used. Verify the address — tickers can be cloned."}
def search_payload(q):
    """Candidate Solana tokens for a ticker/address query, deduped by base token.
    Each result carries its address so clones are visible before picking."""
    if re.fullmatch(r"[1-9A-HJ-NP-Za-km-z]{32,44}", q):
        t = token_payload(q)
        return [{"name": t["name"], "symbol": t["symbol"], "address": t["address"],
                 "reserve": max(p[1] for p in t["pools"])}]
    d = cg("/onchain/search/pools?query=" + urllib.parse.quote(q))
    best = {}
    for p in d.get("data", []):
        if not p["id"].startswith("solana_"): continue
        reserve = p["attributes"].get("reserve_in_usd")
        if not reserve: continue
        addr = p["relationships"]["base_token"]["data"]["id"].removeprefix("solana_")
        name = p["attributes"].get("name", "")
        symbol = name.split("/")[0].strip() or q.upper()
        reserve = float(reserve)
        if addr not in best or reserve > best[addr]["reserve"]:
            best[addr] = {"name": symbol, "symbol": symbol, "address": addr, "reserve": reserve}
    return sorted(best.values(), key=lambda t: -t["reserve"])[:6]
class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def do_GET(self):
        if self.path.startswith("/api/search"):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).get("q", [""])[0].strip()
            try:
                if not KEY: raise ValueError("COINGECKO_API_KEY not set")
                if not q: raise ValueError("empty query")
                body = json.dumps({"results": search_payload(q)}).encode(); code = 200
            except Exception as e:
                body = json.dumps({"error": str(e)}).encode(); code = 400
            self.send_response(code); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
        elif self.path.startswith("/api/token"):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).get("q", [""])[0].strip()
            try:
                if not KEY: raise ValueError("COINGECKO_API_KEY not set")
                if re.fullmatch(r"[1-9A-HJ-NP-Za-km-z]{32,44}", q):
                    payload = token_payload(q)
                else:  # ticker: pick highest-reserve pool's base token, surface its address
                    d = cg("/onchain/search/pools?query=" + urllib.parse.quote(q))
                    cands = [p for p in d.get("data", []) if p["id"].startswith("solana_")
                             and p["attributes"].get("reserve_in_usd")]
                    if not cands: raise ValueError("no Solana pool found for ticker")
                    best = max(cands, key=lambda p: float(p["attributes"]["reserve_in_usd"]))
                    addr = best["relationships"]["base_token"]["data"]["id"].removeprefix("solana_")
                    payload = token_payload(addr)
                body = json.dumps(payload).encode(); code = 200
            except Exception as e:
                body = json.dumps({"error": str(e)}).encode(); code = 400
            self.send_response(code); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
        else:
            super().do_GET()
if __name__ == "__main__":
    print("http://localhost:8000"); ThreadingHTTPServer(("127.0.0.1", 8000), H).serve_forever()
