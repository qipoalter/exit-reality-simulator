"""Exit model mirror for tests. L = reserve/2 (balanced constant-product approx).

Round-trip cost simplifies analytically: with spot value v = L*x/(L+x) and
exit = L*v/(L+v), exit/x = L/(L+2x), so cost fraction = 2x/(L+2x).
Inverting gives the largest size whose cost stays at a chosen fraction p:
x = p*L / (2*(1-p)).
"""

def simulate(reserve, x):
    if reserve <= 0 or x <= 0: raise ValueError("reserve and amount must be positive")
    L = reserve / 2
    spot = L * x / (L + x)
    exit_value = L * spot / (L + spot)
    return {"spot": spot, "exit": exit_value,
            "cost_pct": (1 - exit_value / x) * 100,
            "impact_pct": (1 - spot / x) * 100}

def safe_size(reserve, cost_pct):
    """Largest USD size whose round-trip cost is at most cost_pct percent."""
    if reserve <= 0: raise ValueError("reserve must be positive")
    if not 0 < cost_pct < 100: raise ValueError("cost_pct must be between 0 and 100")
    p = cost_pct / 100
    L = reserve / 2
    return p * L / (2 * (1 - p))

def usd_to_tokens(usd, price):
    """Token amount a USD size represents at the spot price (before impact)."""
    if usd <= 0 or price is None or price <= 0:
        raise ValueError("usd and a positive price are required")
    return usd / price

def tokens_to_usd(tokens, price):
    if tokens <= 0 or price is None or price <= 0:
        raise ValueError("tokens and a positive price are required")
    return tokens * price

def volume_flag(amount_usd, volume24_usd):
    """True if the size exceeds reported 24h volume, False if it does not,
    None when volume is not reported (never invent a flag)."""
    if volume24_usd is None: return None
    return amount_usd > volume24_usd

def verdict(cost_pct):
    """UI verdict band: comfortable <2%, careful <10%, otherwise trapped.
    Thresholds are ours, not CoinGecko fields."""
    if cost_pct < 2: return "comfortable"
    if cost_pct < 10: return "careful"
    return "trapped"

def loss_usd(reserve, x):
    """Dollars lost on the round trip at unchanged price (x - exit)."""
    return x - simulate(reserve, x)["exit"]
