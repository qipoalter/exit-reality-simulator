import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from model import simulate, safe_size, usd_to_tokens, tokens_to_usd, volume_flag
from server import parse_volume24

# Live CoinGecko snapshot, 14 Dec 2026 ~18:13 WIB (deepest pool / price / 24h vol)
BONK = {"reserve": 180717.3125, "price": 0.000001882739869, "volume24": 169885.337932181}
CHIPS = {"reserve": 2484.1415, "price": 0.000003226385502, "volume24": 316.9537744134}

class SafeSize(unittest.TestCase):
    def test_safe_size_hits_threshold_exactly(self):
        for reserve in (BONK["reserve"], CHIPS["reserve"], 1000, 10_000_000):
            for pct in (2, 5):
                cost = simulate(reserve, safe_size(reserve, pct))["cost_pct"]
                self.assertAlmostEqual(cost, pct, places=9)
    def test_bonk_safe_sizes(self):
        self.assertAlmostEqual(safe_size(BONK["reserve"], 2), 922.03, places=2)
        self.assertAlmostEqual(safe_size(BONK["reserve"], 5), 2377.86, places=2)
    def test_chips_safe_sizes(self):
        self.assertAlmostEqual(safe_size(CHIPS["reserve"], 2), 12.67, places=2)
        self.assertAlmostEqual(safe_size(CHIPS["reserve"], 5), 32.69, places=2)
    def test_just_above_safe_size_exceeds(self):
        x = safe_size(CHIPS["reserve"], 2)
        self.assertGreater(simulate(CHIPS["reserve"], x * 1.01)["cost_pct"], 2)
        self.assertLess(simulate(CHIPS["reserve"], x * 0.99)["cost_pct"], 2)
    def test_invalid(self):
        for args in [(0, 2), (-5, 2), (1000, 0), (1000, 100), (1000, 150)]:
            with self.assertRaises(ValueError): safe_size(*args)

class TokenConversion(unittest.TestCase):
    def test_tiny_price_bonk(self):
        tokens = usd_to_tokens(500, BONK["price"])
        self.assertAlmostEqual(tokens, 265_570_411, delta=2)
        self.assertAlmostEqual(tokens_to_usd(tokens, BONK["price"]), 500, places=9)
    def test_roundtrip_both_ways(self):
        for price in (BONK["price"], CHIPS["price"], 150.25, 0.5):
            self.assertAlmostEqual(
                tokens_to_usd(usd_to_tokens(123.45, price), price), 123.45, places=9)
            self.assertAlmostEqual(
                usd_to_tokens(tokens_to_usd(9876.5, price), price), 9876.5, places=6)
    def test_invalid_price(self):
        for bad in (None, 0, -1):
            with self.assertRaises(ValueError): usd_to_tokens(100, bad)
            with self.assertRaises(ValueError): tokens_to_usd(100, bad)

class VolumeFlag(unittest.TestCase):
    def test_flag_triggers_for_thin_token(self):
        self.assertTrue(volume_flag(500, CHIPS["volume24"]))
    def test_no_flag_under_volume(self):
        self.assertFalse(volume_flag(100, CHIPS["volume24"]))
        self.assertFalse(volume_flag(10_000, BONK["volume24"]))
    def test_equal_is_not_flagged(self):
        self.assertFalse(volume_flag(CHIPS["volume24"], CHIPS["volume24"]))
    def test_missing_volume_never_flags(self):
        self.assertIsNone(volume_flag(10_000, None))
    def test_parse_volume24(self):
        self.assertEqual(parse_volume24({"volume_usd": {"h24": "316.95"}}), 316.95)
        self.assertEqual(parse_volume24({"volume_usd": {"h24": 0}}), 0.0)
        for attrs in ({}, {"volume_usd": None}, {"volume_usd": {}},
                      {"volume_usd": {"h24": None}}, {"volume_usd": {"h24": "n/a"}},
                      {"volume_usd": {"h24": -5}}, {"volume_usd": "x"}):
            self.assertIsNone(parse_volume24(attrs), attrs)

if __name__ == "__main__":
    unittest.main()
