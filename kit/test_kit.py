import io
import json
import unittest
import zipfile

from build import packages
from kit import check


class KitTests(unittest.TestCase):
    def test_portable_archives(self):
        first = dict(packages())
        self.assertTrue(first)
        self.assertEqual(first, dict(packages()))
        for name, data in first.items():
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                self.assertEqual(archive.namelist(), ["manifest.json"])
                m = check(archive.read("manifest.json"))
                self.assertEqual(name, f"{m['id']}-v{m['version']}")
                self.assertIn("svg", m["icon"])

    def test_unknown_authority_and_active_icons(self):
        with zipfile.ZipFile(io.BytesIO(next(packages())[1])) as archive:
            m = check(archive.read("manifest.json"))
        for changes in (dict(permissions=["tabs"]), dict(background="worker.js"),
                        dict(icon={"svg": "<svg><script/></svg>"})):
            with self.assertRaises(ValueError):
                check(json.dumps(m | changes).encode())
