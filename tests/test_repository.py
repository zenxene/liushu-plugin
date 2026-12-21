import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_FILES = [
    ROOT / "README.md",
    ROOT / "CONTRIBUTING.md",
    ROOT / "NOTICE.md",
    ROOT / "plugins/rss/README.md",
]


class RepositoryTests(unittest.TestCase):
    def test_local_markdown_targets_exist(self):
        missing = []
        for markdown in MARKDOWN_FILES:
            text = markdown.read_text(encoding="utf-8")
            targets = re.findall(r"!?\[[^]]*\]\(([^)]+)\)", text)
            for target in targets:
                target = target.strip().split("#", 1)[0]
                if not target or target.startswith(("http://", "https://", "mailto:")):
                    continue
                if not (markdown.parent / target).resolve().exists():
                    missing.append(f"{markdown.relative_to(ROOT)}: {target}")
        self.assertEqual(missing, [])

    def test_no_tidings_product_assets_or_legacy_opml_names(self):
        self.assertFalse((ROOT / "assets/tidings").exists())
        legacy = [path.name for path in (ROOT / "plugins/rss/opml").glob("tidings-*.opml")]
        self.assertEqual(legacy, [])

    def test_workflow_runs_plugin_validation(self):
        workflow = (ROOT / ".github/workflows/validate.yml").read_text(encoding="utf-8")
        for command in (
            "python -m unittest discover -s tests -v",
            "python scripts/catalog.py check",
            "python scripts/build_registry.py --check",
        ):
            self.assertIn(command, workflow)
        self.assertNotIn("generate_source_appendix", workflow)

    def test_manifest_and_registry_are_linked_from_docs(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("registry.json", readme)
        self.assertIn("schema/plugin.schema.json", readme)
        self.assertIn("source.catalog.rss", readme)
        registry = json.loads((ROOT / "registry.json").read_text(encoding="utf-8"))
        self.assertEqual(registry["repository"], "liushu-plugin")
        self.assertEqual([plugin["id"] for plugin in registry["plugins"]], ["rss"])


if __name__ == "__main__":
    unittest.main()
