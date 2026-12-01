"""Home Assistant and HACS show the integration's own icon and logo.

Since 2026.3 a custom integration carries them in brand/ next to its code;
without them it gets the grey placeholder. Same slab tile as the other modules.
"""

from __future__ import annotations

import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRAND = ROOT / "custom_components/gentle_cover/brand"


def png_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()[:24]
    assert data[:8] == b"\x89PNG\r\n\x1a\n", f"{path.name} is not a PNG"
    return struct.unpack(">II", data[16:24])


class BrandTest(unittest.TestCase):
    def test_every_brand_image_is_there_at_its_size(self):
        for prefix in ("", "dark_"):
            for suffix, scale in (("", 1), ("@2x", 2)):
                with self.subTest(prefix=prefix, suffix=suffix):
                    self.assertEqual((256 * scale, 256 * scale), png_size(BRAND / f"{prefix}icon{suffix}.png"))
                    self.assertEqual((440 * scale, 128 * scale), png_size(BRAND / f"{prefix}logo{suffix}.png"))

    def test_the_source_is_the_shared_slab_tile(self):
        svg = (ROOT / "tools/brand/icon.svg").read_text()
        self.assertIn('d="M48 0H256V256H0V48A48 48 0 0 1 48 0Z" fill="#0E1012"', svg)
        self.assertIn('stroke="#F36D21" stroke-width="18"', svg)


if __name__ == "__main__":
    unittest.main()
