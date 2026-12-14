# Exit Reality Simulator

**Can you actually get out?** Buying a Solana token is easy. This tool shows what a position is worth when you sell it all back into the same pool — before you put money in.

Nothing is preloaded. Search for a token yourself (type a token name, or paste its contract address, then press Search), pick it from the results — every result shows its full address, pool money, and a one-tap Copy address button, because names can be cloned — then set the size three synced ways: drag the $10–$10,000 slider (starts at $100), type a dollar amount, or type a token amount on the card (converted at the live CoinGecko spot price, so very cheap tokens show amounts like 266,591,320 BONK ≈ $500; suffixes like `100M` work, and typed amounts can go beyond the slider range). Each card shows in plain language: tokens you would actually receive, spot value, what selling it all back now returns, the round-trip cost, a clear verdict (comfortable / careful / trapped size), the **safe size** ("you can trade up to about $922 before exit cost passes 2%", with the 5% threshold too), and 24h traded volume — with a warning when your size is bigger than everything traded in the last 24 hours. Search a second token to compare both exits side by side at the same size, with a plain-language winner line including both safe sizes. Exit-cost curves (with 2%/5% lines) show each pool's real capacity, and the pool tables show the reserve behind every number.

![Dashboard](docs/dashboard.svg)

Live snapshot examples (CoinGecko, 14 Dec 2026 ~21:00 WIB, as shown in demo v6): $500 into BONK (deepest pool money $180,897, price $0.00000188, 24h volume $173,885) is ≈266.6M BONK at spot (≈265.1M actually received) and costs ~1.1% round trip ($5.47); its safe size is ~$922.94 at 2% (~$2,380 at 5%). $500 into CHIPS, a thin token (pool money $2,488, 24h volume $317), costs ~44.6% ($223) even if the price never moves, its safe size is only ~$12.69 at 2% (~$32.74 at 5%), and $500 exceeds its whole day of trading, so the volume warning fires; at $100 the warning clears but exiting still costs ~13.9%.

## Run it

No dependencies. Python 3.10+.

```bash
cp .env.example .env   # put your CoinGecko key in COINGECKO_API_KEY
export COINGECKO_API_KEY=your_key_here
python3 server.py      # http://localhost:8000
```

Search and lookup use your key server-side; it is never sent to the browser or committed.

Tests: `python3 -m unittest discover tests` (26 offline tests, including safe-size inversion, token↔USD conversion at tiny prices, volume-flag parsing, verdict bands, and UI contract checks: search-first empty state, exact placeholder, copy-address feedback, official CoinGecko logo attribution badge, no secret in the page).

## How CoinGecko API is used

CoinGecko Onchain data is the core input: `/onchain/networks/solana/tokens/{address}?include=top_pools` for token price, 24h volume (`volume_usd.h24`) and pool reserves, and `/onchain/search/pools` to resolve tickers (highest-reserve Solana pool wins, and the resolved address is always shown because tickers can be cloned). Every figure traces to a pool reserve, price, or volume from this API; if volume is not reported, the card says so and no volume warning is invented. Data is attributed wherever shown: a "Data powered by" badge with the official CoinGecko combination mark (symbol + white wordmark) sits in the header and footer and links to https://www.coingecko.com. The logo file `assets/coingecko-logo-white.svg` is CoinGecko's official static asset, copied unmodified from https://static.coingecko.com/s/coingecko-logo-white-750bdea438e850281f784dffc8f4fd498415754f088d655a1140849745cb66ac.svg (the Brand Kit at brand.coingecko.com was Cloudflare-blocked for direct download); it is served as-is by `server.py` and never redrawn or altered.

## How Solana is used

All pools, tokens and reserves are Solana onchain data. The product answers a Solana-specific long-tail problem: thousands of new tokens launch into pools too thin to exit. No wallet connection, no transaction, no trading.

## Model and limitations

Open, conservative estimate: the deepest pool is treated as a balanced constant-product pool (money side L = reserve / 2). Buying $x receives spot value L·x/(L+x); selling that back into the unchanged pool returns L·v/(L+v). Round-trip cost simplifies to exactly 2x/(L+2x), so the safe size for a cost cap p is solved analytically as x = p·L/(2(1−p)) — a property of pool depth, not a recommendation. Token amounts convert at the spot price before pool impact, so tokens actually received are a little fewer (shown on the card). Real pools may be concentrated-liquidity, routed, or fee-charging; other traders move prices; tokens can become unsellable for reasons outside this model. This is not a quote, prediction, signal, or financial advice. Verdict thresholds (<2% comfortable, <10% careful, otherwise trapped) are ours, not CoinGecko fields.

Built during the Long Tail hackathon (Dec 2026) as a separate project for the Trading & Financial Markets track. MIT license.


Update 14 Des malam (audit juara v5): desain CoinGecko hijau + gradasi Solana ungu-hijau, badge atribusi simetris ikon+nama CoinGecko (ikon buatan sendiri, bukan logo resmi) di header+footer, tombol Copy address dengan feedback "Copied ✓" di hasil/picked/kartu, petunjuk search nama/paste contract address diperjelas, wording kartu diperjelas ("What you actually receive", "You lose getting out $ · %", "pool money" menggantikan jargon reserve), default ukuran $100, debounce input ketik. Demo v5 (output/demo-v5.mp4, 102 detik, 1920×1080 30fps, caption karaoke sinkron narasi) menunjukkan hook, paste contract address BONK, copy address, slider $100→$500, ketik 100M BONK sinkron, ketik $500 kembali, titik aman, compare CHIPS trapped + flag volume + winner line, slider turun $100 flag hilang, kurva exit-cost + tabel pool, method/limits + atribusi. Angka snapshot live 14 Des ~21:00 WIB.

Update 14 Des malam (badge resmi v6): ikon gecko buatan sendiri diganti logo resmi CoinGecko (combination mark simbol berwarna + wordmark putih, file `assets/coingecko-logo-white.svg` disalin apa adanya dari aset static resmi CoinGecko, sumber di bagian "How CoinGecko API is used"). Badge header+footer identik/simetris: teks "Data powered by" + logo resmi, hyperlink https://www.coingecko.com. Demo dirender ulang jadi output/demo-v6.mp4 (102,7 detik, 1920×1080 30fps, caption karaoke; narasi penutup "Data powered by CoinGecko"), badge resmi tampil di header setiap frame, footer scene method, dan kartu penutup. Angka snapshot tetap 14 Des ~21:00 WIB.
