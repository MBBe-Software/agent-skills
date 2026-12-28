import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class CatalogTests(unittest.TestCase):
    def test_repository_skills_share_one_source(self):
        source = ROOT / ".agents/skills"
        alias = ROOT / ".claude/skills"
        self.assertTrue(alias.is_symlink())
        self.assertEqual(alias.readlink(), Path("../.agents/skills"))
        self.assertEqual(alias.resolve(), source.resolve())
        skills = list(source.glob("*/SKILL.md"))
        self.assertTrue(skills)
        for skill in skills:
            mirrored = alias / skill.parent.name / "SKILL.md"
            self.assertTrue(skill.samefile(mirrored))

    def test_catalogs_match_and_sources_exist(self):
        codex = json.loads((ROOT/".agents/plugins/marketplace.json").read_text())
        claude = json.loads((ROOT/".claude-plugin/marketplace.json").read_text())
        self.assertEqual(codex["name"], claude["name"])
        # Claude-only mods (function hooks, no skills) are not offered to Codex.
        mods = {p["name"] for p in claude["plugins"] if (ROOT/p["source"]/"hooks/hooks.json").is_file()}
        # Third-party-only plugins (no Claude manifest) are not offered to Claude Code.
        third_party = {p["name"] for p in codex["plugins"]
                       if not (ROOT/p["source"]["path"]/".claude-plugin").exists()}
        self.assertEqual({p["name"] for p in codex["plugins"]} - third_party, {p["name"] for p in claude["plugins"]} - mods)
        self.assertFalse(third_party & {p["name"] for p in claude["plugins"]})
        for name in mods:
            directory = ROOT/f"plugins/{name}"
            manifest = json.loads((directory/".claude-plugin/plugin.json").read_text())
            self.assertEqual(manifest["name"], name)
            self.assertFalse((directory/".codex-plugin").exists())
            self.assertTrue(json.loads((directory/"hooks/hooks.json").read_text())["modules"])
        claude_sources = {p["name"]: p["source"] for p in claude["plugins"]}
        for entry in codex["plugins"]:
            self.assertEqual(entry["source"]["source"], "local")
            source = entry["source"]["path"]
            directory = ROOT/source
            if entry["name"] in third_party:
                self.assertEqual(source, f"./plugins/{entry['name']}")
                paths = (".codex-plugin/plugin.json", ".codex-plugin/plugin.json", "plugin.json")
            else:
                self.assertEqual(source, claude_sources[entry["name"]])
                paths = (".claude-plugin/plugin.json", ".codex-plugin/plugin.json", "plugin.json")
            manifests = [json.loads((directory/p).read_text()) for p in paths]
            self.assertTrue(all(p["name"] == entry["name"] for p in manifests))
            self.assertEqual(manifests[0]["version"], manifests[1]["version"])
            self.assertTrue(list((directory/"skills").glob("*/SKILL.md")))
            muse = json.loads((directory/".muse-plugin/plugin.json").read_text())
            self.assertEqual((muse["schemaVersion"], muse["name"], muse["version"]),
                             (1, entry["name"], manifests[0]["version"]))
            self.assertEqual(muse["compat"], {"source": "native", "manifestDir": ".muse-plugin"})
            # Muse lists skills explicitly; every skill directory must be declared and exist.
            declared = {s["id"]: s["path"] for s in muse["capabilities"]["skills"]}
            self.assertEqual(set(declared), {p.parent.name for p in (directory/"skills").glob("*/SKILL.md")})
            for skill_id, path in declared.items():
                self.assertEqual(path, f"skills/{skill_id}/SKILL.md")

    def test_portable_install_and_refuse_overwrite(self):
        spec = importlib.util.spec_from_file_location("install", ROOT/"scripts/install_skill.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as directory:
            target = module.install("github-maintenance", directory)
            self.assertTrue((target/"SKILL.md").is_file())
            with self.assertRaises(FileExistsError):
                module.install("github-maintenance", directory)
            with self.assertRaises(ValueError):
                module.install("../invalid", directory)
