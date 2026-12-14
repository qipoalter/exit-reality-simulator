import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from model import simulate
class T(unittest.TestCase):
    def test_tiny_trade_near_zero_cost(self):
        self.assertLess(simulate(180722.68, 10)["cost_pct"], 0.1)
    def test_thin_pool_traps(self):
        self.assertGreater(simulate(1516.33, 500)["cost_pct"], 40)
    def test_cost_grows_with_size(self):
        costs=[simulate(10000,x)["cost_pct"] for x in (10,100,1000,10000)]
        self.assertEqual(costs, sorted(costs))
    def test_exit_never_exceeds_input(self):
        for x in (10,100,1000,100000):
            self.assertLessEqual(simulate(5000,x)["exit"], x)
    def test_invalid(self):
        with self.assertRaises(ValueError): simulate(0,100)
        with self.assertRaises(ValueError): simulate(1000,0)
    def test_bonk_500(self):
        s=simulate(180722.68,500); self.assertAlmostEqual(s["cost_pct"],1.09,places=1)
if __name__=="__main__": unittest.main()
