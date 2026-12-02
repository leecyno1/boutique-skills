import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# uzi-skill v3.9.2 passes a stock code to ak.stock_zh_a_gdhs, whose symbol only
# accepts a quarter date: it pages the whole market (~5 min) and returns other
# stocks' rows. Patched locally; upstream sync may overwrite the fix silently.
UZI_CAPITAL_FLOW = (
    ROOT
    / "skills"
    / "default"
    / "uzi-skill"
    / "skills"
    / "deep-analysis"
    / "scripts"
    / "fetch_capital_flow.py"
)


class VendoredPatchGuardTests(unittest.TestCase):
    def test_uzi_holder_history_not_whole_market_scan(self):
        source = UZI_CAPITAL_FLOW.read_text(encoding="utf-8")
        self.assertNotIn("stock_zh_a_gdhs(symbol=ti.code)", source)
        self.assertNotIn('.get("股东户数", 0)', source)


if __name__ == "__main__":
    unittest.main()
