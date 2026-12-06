"""Cross-check both firmware defaults against every visible binding in the other layout."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "config"


def load_bindings(layout):
    text = (ROOT / f"GeaconEquinox_{layout.upper()}.keymap").read_text()
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return [
        [" ".join(binding.split()) for binding in re.findall(r"&[^&]+", row)]
        for row in re.findall(r"\bbindings\s*=\s*<([^>]+)>;", text)
    ]


class CrossLayoutTest(unittest.TestCase):
    def test_stock_indices_survive_both_directions_on_all_layers(self):
        text = (ROOT / "equinox_layouts.dtsi").read_text()
        maps = {
            name: list(map(int, values.split()))
            for name, values in re.findall(
                r"physical-layout = <&layout_(US|JIS)>;\s*positions = <([^>]+)>;", text
            )
        }
        for stock, selected, visible_keys in [("US", "JIS", 64), ("JIS", "US", 63)]:
            with self.subTest(stock=stock):
                self.assertEqual(sorted(maps[stock]), list(range(67)))
                self.assertEqual(sorted(maps[selected]), list(range(67)))
                idx = dict(zip(maps[selected], maps[stock]))
                for original, expected in zip(load_bindings(stock), load_bindings(selected)):
                    self.assertEqual([original[idx[i]] for i in range(visible_keys)],
                                     expected[:visible_keys])
