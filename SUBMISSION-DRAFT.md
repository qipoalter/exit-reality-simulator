# Submission draft — Long Tail Trading & Financial Markets
Listing: https://superteam.fun/earn/listing/long-tail-trading-and-financial-markets-with-coingecko-data/
Deadline 16 Des 2026 06:59 WIB. Belum dipublish/disubmit.

## Project name and one-line pitch
Exit Reality Simulator — can you actually get out? Search a Solana token yourself, optionally add a second to compare, set a size by slider, dollars, or token amount (all synced), copy any contract address with one tap to verify it, and see what selling it all back into the same pool really returns, your safe size before exit cost passes 2%, and a warning when your size beats a whole day of trading — from live CoinGecko pool reserves, price, and 24h volume.

## What role does CoinGecko API play?
CoinGecko Onchain data is the core input: token + top pools for price, 24h volume (`volume_usd.h24`) and reserves, pool search for ticker resolution (highest-reserve Solana pool, address always shown). Price powers the token-amount input (266.6M BONK ≈ $500 at $0.00000188), volume powers the bigger-than-a-day-of-trading warning (never invented when volume is unreported). Lookup runs server-side with the user's own key; demo numbers are a labelled live snapshot from 14 Dec 2026 ~21:00 WIB.

## How does your project use Solana?
All tokens and pools are Solana onchain data. It sizes positions against real Solana pool depth — $500 into BONK costs ~1.1% round trip with a ~$922.94 safe size at 2%; $500 into a thin token (CHIPS, $2,488 pool money, $317 traded in 24h) costs ~44.6% even with no price move, its safe size is ~$12.69, and the size exceeds its whole day of trading. No wallet, no trading, no prediction.

## Feedback on CoinGecko API
Top-pools reserve is exactly the right primitive for position sizing, and `volume_usd.h24` on the token endpoint makes the volume warning possible without extra calls. Ticker search returns clones, so resolving by highest reserve and surfacing the address is essential. Missing reserve/volume fields must be excluded or shown as not reported, never read as zero.

## Anything else
Separate project from my AI Agents (AIDA Lens) and Analytics (Survival Index) entries, per multi-track rules. Model and limitations are stated openly in the app and README; verdict thresholds are ours, not CoinGecko fields.

## Demo script (~103 detik, sesuai output/demo-v6.mp4)
1. Hook: buying is easy, getting out is where money leaks. Layar kosong search-first, nothing preloaded.
2. Paste contract address BONK, tekan Search, cek alamat penuh + pool money di hasil (anti-klon), pilih.
3. Copy address satu tap → feedback "Copied ✓".
4. Slider $100→$500: terima ≈265,1M BONK, biaya keluar ~1,1% ($5,47), comfortable exit.
5. Ketik jumlah token 100M BONK → USD + slider sinkron ke $187,55; ketik $500 → jumlah token ikut kembali.
6. Titik aman BONK: ~$922,94 sebelum biaya keluar melewati 2% (~$2.380 sebelum 5%).
7. Ketik CHIPS di slot compare, Search, pilih. Compare $500 side-by-side: CHIPS 44,6% cost — trapped, titik aman cuma ~$12,69, flag volume muncul ($500 > $317 volume 24 jam), winner line.
8. Slider turun ke $100: flag volume hilang, biaya keluar CHIPS tetap ~13,9%.
9. Kurva exit-cost (garis 2%/5%) + tabel pool di balik angka.
10. Method/limitations terbuka ("not reported", tidak pernah dikarang) + badge atribusi resmi "Data powered by" + logo CoinGecko di header/footer, penutup.

Update 14 Des malam (audit juara v5): desain hijau CoinGecko + gradasi Solana, badge atribusi simetris, copy address, petunjuk search diperjelas, 26 test offline. Demo v5 102 detik 30fps caption karaoke. Belum dipublish/disubmit.
Update 14 Des malam (badge resmi v6): badge atribusi memakai logo resmi CoinGecko (assets/coingecko-logo-white.svg, disalin apa adanya dari aset static resmi CoinGecko) dengan teks "Data powered by", hyperlink https://www.coingecko.com, identik/simetris di header+footer; ikon buatan sendiri dihapus. Demo v6 102,7 detik 30fps caption karaoke. Belum dipublish/disubmit.
