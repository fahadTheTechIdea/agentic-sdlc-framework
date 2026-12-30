import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import zero_hour as zh


class ZeroHourTests(unittest.TestCase):
    def test_repair_and_undo(self):
        for data in (b"HeatEffects=yes\r\nResolution = invalid\r\n", b"HeatEffects=yes"):
            with TemporaryDirectory() as tmp:
                path = Path(tmp) / "Options.ini"
                path.write_bytes(data)
                self.assertEqual(zh.prepare(data)[1], data)
                result = zh.prepare(data, "1280 800")[1]
                self.assertIn(b"Resolution = 1280 800", result)
                zh.care.commit(path, data, result)
                zh.care.commit(path, result, data, True)
                self.assertEqual(path.read_bytes(), data)

    def test_unsafe_inputs(self):
        for data in (b"Other=1", b"HeatEffects=no\nResolution=bad\nResolution=800 600",
                     b"HeatEffects=no\nResolution=bad ; comment"):
            with self.assertRaises(ValueError):
                zh.prepare(data, "1280 800")

    def test_archive(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "Options.ini"
            before = b"HeatEffects=no\nResolution=800 600"
            path.write_bytes(before)
            after = zh.prepare(before, "1280 800")[1]
            zh.care.commit(path, before, after)
            with self.assertRaises(ValueError):
                zh.archive(path, before, after)
            saved = zh.archive(path, after, before)
            self.assertEqual(saved.read_bytes(), before)
            self.assertIsNone(zh.care.backup(path))
            self.assertEqual(path.read_bytes(), after)
            path.write_bytes(before)
            zh.care.commit(path, before, after)
            with self.assertRaises(ValueError):
                zh.archive(path, after, before)
            self.assertEqual(saved.read_bytes(), before)
