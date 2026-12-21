import hashlib
import json
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from scripts.build_registry import REGISTRY_PATH, REPO_ROOT, build_registry, render, safe_relative
from scripts.catalog import PACKS, normalize_url, validate_catalog

PLUGIN_DIR = REPO_ROOT / "plugins/rss"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class PluginContractTests(unittest.TestCase):
    def test_json_schema_files_are_valid_json(self):
        for name in ("schema/plugin.schema.json", "schema/rss-catalog.schema.json"):
            payload = json.loads((REPO_ROOT / name).read_text(encoding="utf-8"))
            self.assertEqual(payload.get("$schema"), "https://json-schema.org/draft/2020-12/schema")

    def test_rss_manifest_declares_data_only_plugin(self):
        manifest = json.loads((PLUGIN_DIR / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["schema_version"], 1)
        self.assertEqual(manifest["id"], "rss")
        self.assertEqual(manifest["type"], "source.catalog.rss")
        self.assertEqual(manifest["auth"], "none")
        self.assertIsNone(manifest["risk_notice"])
        self.assertRegex(manifest["version"], r"^\d+\.\d+\.\d+$")
        entry = manifest["entry"]
        self.assertEqual(entry["catalog"], "data/feeds.json")
        self.assertEqual(entry["opml_dir"], "opml")
        self.assertEqual(entry["checksums"], "opml/SHA256SUMS.txt")
        self.assertEqual(set(entry["packs"]), set(PACKS))
        for pack_id, pack in entry["packs"].items():
            self.assertEqual(pack["file"], PACKS[pack_id][0])
            self.assertTrue((PLUGIN_DIR / "opml" / pack["file"]).is_file())

    def test_rss_plugin_contains_no_executable_code(self):
        executable_suffixes = {".py", ".js", ".mjs", ".cjs", ".ts", ".sh", ".exe", ".dll", ".dylib"}
        files = [path for path in PLUGIN_DIR.rglob("*") if path.is_file()]
        self.assertTrue(files)
        self.assertEqual([path.relative_to(PLUGIN_DIR) for path in files if path.suffix in executable_suffixes], [])

    def test_registry_is_current_and_hashes_match(self):
        current = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        expected = build_registry()
        self.assertEqual(current, expected)
        self.assertEqual(REGISTRY_PATH.read_text(encoding="utf-8"), render(expected))
        for plugin in current["plugins"]:
            self.assertIsNone(plugin["risk_notice"])
            self.assertTrue(plugin["files"])
            for relative, digest in plugin["files"].items():
                path = REPO_ROOT / relative
                self.assertTrue(path.is_file(), relative)
                self.assertEqual(sha256(path), digest, relative)

    def test_opml_checksums_are_valid_and_branded(self):
        opml_dir = PLUGIN_DIR / "opml"
        checksum_lines = (opml_dir / "SHA256SUMS.txt").read_text(encoding="utf-8").strip().splitlines()
        checksum_map = {}
        for line in checksum_lines:
            digest, name = line.split("  ", 1)
            checksum_map[name] = digest
        expected_files = {path.name for path in opml_dir.glob("*.opml")}
        self.assertEqual(set(checksum_map), expected_files)
        for name, digest in checksum_map.items():
            self.assertEqual(sha256(opml_dir / name), digest, name)
            self.assertNotIn("tidings", name.lower())
        root = ET.parse(opml_dir / "liushu-rss-top200.opml").getroot()
        owner = root.findtext("./head/ownerName")
        self.assertEqual(owner, "流枢插件社区")
        self.assertEqual(root.findtext("./head/title"), "流枢 RSS · 精选 Top 200")

    def test_catalog_matches_schema_invariants(self):
        catalog = json.loads((PLUGIN_DIR / "data/feeds.json").read_text(encoding="utf-8"))
        self.assertEqual(validate_catalog(catalog), [])
        feeds = catalog["feeds"]
        self.assertEqual(len(feeds), 718)
        self.assertEqual(len({feed["id"] for feed in feeds}), len(feeds))
        self.assertEqual(len({normalize_url(feed["feed_url"]) for feed in feeds}), len(feeds))
        for feed in feeds:
            self.assertRegex(feed["feed_url"], r"^https?://")
            self.assertIn("all", feed["packs"])
            self.assertTrue(feed["title"].strip())
        top = [feed for feed in feeds if "top200" in feed["packs"]]
        self.assertEqual(len(top), 200)

    def test_safe_relative_rejects_escape(self):
        with self.assertRaises(ValueError):
            safe_relative(PLUGIN_DIR, "../rss/plugin.json")
        with self.assertRaises(ValueError):
            safe_relative(PLUGIN_DIR, "/etc/passwd")


if __name__ == "__main__":
    unittest.main()
