from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import care


class CareTests(unittest.TestCase):
    def test_roundtrip(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "Options.ini"
            data = b"Other=\xff\r\nResolution = 800 600\r\nAntiAliasing=3\r\nHeatEffects=yes\r\nUseShadowVolumes=yes"
            path.write_bytes(data)
            _, result, changes = care.edit(data, "1280 800", True)
            self.assertEqual(len(changes), 4)
            care.commit(path, data, result)
            self.assertEqual(path.read_bytes(), b"Other=\xff\r\nResolution = 1280 800\r\nAntiAliasing=0\r\nHeatEffects=no\r\nUseShadowVolumes=no")
            self.assertEqual(care.read(care.backup(path)), data)
            care.commit(path, result, data, True)
            self.assertEqual(path.read_bytes(), data)
            self.assertIsNone(care.backup(path))

    def test_conflicts(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "Options.ini"
            a, b, c = (b"Resolution=" + x for x in (b"800 600", b"1280 800", b"1024 768"))
            path.write_bytes(a)
            with self.assertRaises(ValueError):
                care.commit(path, c, b)
            care.commit(path, a, b)
            path.write_bytes(c)
            with self.assertRaises(ValueError):
                care.commit(path, c, a, True)
            self.assertEqual(path.read_bytes(), c)
            path.write_bytes(b)
            care.backup(path).write_bytes(c)
            with self.assertRaises(ValueError):
                care.commit(path, b, c, True)
            self.assertEqual(path.read_bytes(), b)

    def test_bad_keys(self):
        for data in (b"Other=1", b"Resolution=x", b"Resolution=800 600\nresolution=800 600"):
            with self.assertRaises(ValueError):
                care.edit(data, "1280 800")
