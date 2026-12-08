"""Check the published Autosheet manifests without contacting the hosted service."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

def manifest(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

class DistributionTests(unittest.TestCase):
    def test_both_marketplaces_install_the_same_directory(self):
        claude = manifest(ROOT / ".claude-plugin" / "marketplace.json")
        codex = manifest(ROOT / ".agents" / "plugins" / "marketplace.json")
        claude_entries = [entry for entry in claude["plugins"] if entry["name"] == "autosheet"]
        codex_entries = [entry for entry in codex["plugins"] if entry["name"] == "autosheet"]
        self.assertEqual(len(claude_entries), 1, "Claude marketplace must list Autosheet once")
        self.assertEqual(len(codex_entries), 1, "Codex marketplace must list Autosheet once")
        path = (ROOT / claude_entries[0]["source"]).resolve()
        self.assertEqual(path, (ROOT / codex_entries[0]["source"]["path"]).resolve())
        self.assertTrue(path.is_relative_to(ROOT))
        self.assertTrue(path.is_dir())

    def test_release_versions_and_shared_connection(self):
        plugin = ROOT / "plugins" / "autosheet"
        claude = manifest(plugin / ".claude-plugin" / "plugin.json")
        codex = manifest(plugin / ".codex-plugin" / "plugin.json")
        self.assertEqual(claude["version"], codex["version"])
        self.assertRegex(codex["version"], r"^\d+\.\d+\.\d+$")
        config = plugin / ".mcp.json"
        self.assertEqual((plugin / codex["mcpServers"]).resolve(), config.resolve())
        service = manifest(config)["mcpServers"]["autosheet"]
        self.assertEqual(service["type"], "http")
        self.assertEqual(service["url"], "https://mcp.autosheet.com/mcp")
        if "mcpServers" in claude:
            self.assertEqual(claude["mcpServers"]["autosheet"]["url"].rstrip("/"), service["url"].rstrip("/"))

if __name__ == "__main__":
    unittest.main()
