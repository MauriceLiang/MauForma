"""Offline packet and ballot boundaries. All observations in this file are fixtures."""
import base64
import json
from pathlib import Path
import struct
import tempfile
import unittest
import zlib

from verification.evaluation import blind_review as review


def png(width):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    header = struct.pack(">IIBBBBB", width, 1, 8, 0, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) +
            chunk(b"tEXt", b"Author\0private-identity") +
            chunk(b"IDAT", zlib.compress(bytes(width + 1))) + chunk(b"IEND", b""))


class BlindReviewTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name) / "input"
        self.root.mkdir()
        self.folder = self.root / "out"
        self.manifest = self.root / "study.json"
        self.runs = [{"id": name, "after_capture": name + ".png"} for name in ("private-a", "private-b")]
        for run in self.runs:
            (self.root / run["after_capture"]).write_bytes(png(1))

    def pack(self, **options):
        self.manifest.write_text(json.dumps(dict(runs=self.runs, **options)))
        review.pack(self.manifest, self.folder)

    def test_share_only_neutral_labels_and_pixels(self):
        self.pack(states=["</script><script>marker()"])
        html = (self.folder / "review.html").read_text()
        self.assertNotIn("private-", html)
        self.assertNotIn("</script><script>marker", html)
        key = review.load(self.folder / "order.json")
        self.assertEqual({x["id"] for x in key["order"].values()}, {"private-a", "private-b"})
        _, image, _ = review.capture(self.root, "private-a.png")
        self.assertNotIn(b"private-identity", base64.b64decode(image))
        self.assertIn(image, html)
        with self.assertRaises(FileExistsError):
            self.pack()

    def test_reject_unmatched_states_ids_sizes_and_invalid_images(self):
        with self.assertRaises(ValueError):
            self.pack(states=["initial", "changed"])
        self.runs[1]["id"] = "private-a"
        with self.assertRaises(ValueError):
            self.pack()
        self.runs[1]["id"] = "private-b"
        for data in (png(2), png(1)[:-4], b"unknown", png(1)+b"trailing"):
            (self.root / "private-b.png").write_bytes(data)
            with self.assertRaises(ValueError):
                self.pack()
        self.assertFalse(self.folder.exists())

    def test_symlink_outside_capture_root(self):
        outside = self.root.parent / "outside.png"
        outside.write_bytes(png(1))
        (self.root / "linked.png").symlink_to(outside)
        self.runs[0]["after_capture"] = "linked.png"
        with self.assertRaisesRegex(ValueError, "external"):
            self.pack()

    def test_validate_packet_aliases_and_all_scores(self):
        self.pack()
        key = self.folder / "order.json"
        order = review.load(key)
        path = self.root / "votes.json"
        dims = {d: {"score": 0, "evidence": "test only"} for d in review.DIMENSIONS}
        votes = {alias: dims for alias in order["order"]}
        def decode(packet, ratings):
            path.write_text(json.dumps(dict(packet=packet, ratings=ratings)))
            return review.decode(key, path)

        self.assertEqual(len(decode(order["packet"], votes)["ratings"]), 2)
        with self.assertRaises(ValueError):
            decode("different", votes)
        with self.assertRaises(ValueError):
            decode(order["packet"], {"View 01": dims})
        for score, note in [(True, "test"), (-1, "test"), (5, "test"), (1, "  ")]:
            dims["hierarchy"] = {"score": score, "evidence": note}
            with self.assertRaises(ValueError):
                decode(order["packet"], votes)
        del dims["hierarchy"]
        with self.assertRaises(ValueError):
            decode(order["packet"], votes)
        path.write_text('{"ratings":{}, "ratings":{}}')
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            review.decode(key, path)
