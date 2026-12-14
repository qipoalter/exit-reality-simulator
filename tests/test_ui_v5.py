import os, re, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from model import simulate, verdict, loss_usd

ROOT = os.path.join(os.path.dirname(__file__), "..")
HTML = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()

class VerdictBands(unittest.TestCase):
    def test_thresholds(self):
        self.assertEqual(verdict(0), "comfortable")
        self.assertEqual(verdict(1.99), "comfortable")
        self.assertEqual(verdict(2), "careful")
        self.assertEqual(verdict(9.99), "careful")
        self.assertEqual(verdict(10), "trapped")
        self.assertEqual(verdict(44.6), "trapped")
    def test_live_snapshot_bands(self):
        # 14 Dec 2026 evening snapshot: BONK deep, CHIPS thin
        self.assertEqual(verdict(simulate(180896.66, 500)["cost_pct"]), "comfortable")
        self.assertEqual(verdict(simulate(2487.58, 500)["cost_pct"]), "trapped")
        self.assertEqual(verdict(simulate(2487.58, 100)["cost_pct"]), "trapped")
    def test_loss_usd(self):
        self.assertAlmostEqual(loss_usd(2487.58, 500), 222.84, places=1)
        self.assertAlmostEqual(loss_usd(180896.66, 500), 5.47, places=1)
        self.assertGreater(loss_usd(5000, 500), 0)

class UiContract(unittest.TestCase):
    def test_search_first_empty_state(self):
        self.assertIn("No token picked yet", HTML)
        self.assertEqual(HTML.count("Type token name or contract address…"), 2)
        self.assertEqual(HTML.count(">Search</button>"), 2)
    def test_copy_address_with_feedback(self):
        self.assertIn("copyAddr", HTML)
        self.assertIn("Copied ✓", HTML)
        self.assertGreaterEqual(HTML.count("Copy address"), 2)
    def test_attribution_and_guidance(self):
        # official CoinGecko logo badge, identical in header and footer
        self.assertEqual(HTML.count("Data powered by"), 4)  # aria-label + text, x2
        self.assertEqual(HTML.count('src="assets/coingecko-logo-white.svg"'), 2)
        self.assertEqual(HTML.count('href="https://www.coingecko.com"'), 2)
        self.assertNotIn('class="gecko"', HTML)  # no home-drawn mark
        logo = os.path.join(ROOT, "assets", "coingecko-logo-white.svg")
        self.assertTrue(os.path.isfile(logo))
        with open(logo, encoding="utf-8") as f:
            self.assertIn('viewBox="0 0 2344 512"', f.read())
        self.assertIn("CoinGecko", HTML)
        self.assertIn("paste its <b>contract address</b>", HTML)
        self.assertIn("not reported", HTML)
        self.assertNotIn("not safe", HTML.lower())
    def test_no_secret_or_wallet_language(self):
        self.assertIsNone(re.search(r"CG-[A-Za-z0-9_-]{10,}", HTML))
        self.assertIn("No wallet", HTML)
        self.assertIn("no signal", HTML.lower())

if __name__ == "__main__": unittest.main()
