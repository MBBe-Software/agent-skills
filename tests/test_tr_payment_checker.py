"""Package and installation checks; these do not execute a model or payment flow."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import tempfile
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
NAME = "tr-payment-checker"
PLUGIN = ROOT / "plugins" / NAME
SKILL = PLUGIN / "skills" / NAME


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def relative_links(root):
    """Yield local Markdown targets, excluding upstream site-root archive links."""
    for document in root.rglob("*.md"):
        for target in re.findall(r"\[[^\]]*\]\(([^\s)]+)\)", document.read_text(encoding="utf-8")):
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or not parsed.path or parsed.path.startswith("/"):
                continue
            yield document, (document.parent / unquote(parsed.path)).resolve()


class PaymentSkillPackageTests(unittest.TestCase):
    def test_marketplace_identity_paths_and_versions(self):
        codex = read_json(ROOT / ".agents/plugins/marketplace.json")
        claude = read_json(ROOT / ".claude-plugin/marketplace.json")
        self.assertEqual(codex["name"], claude["name"])
        for catalog in (codex, claude):
            names = [entry["name"] for entry in catalog["plugins"]]
            self.assertEqual(len(names), len(set(names)))
        c_entries = {entry["name"]: entry for entry in codex["plugins"]}
        a_entries = {entry["name"]: entry for entry in claude["plugins"]}
        # Claude-only mods (function hooks) are not in the Codex catalog.
        mods = {n for n, entry in a_entries.items() if (ROOT / entry["source"] / "hooks/hooks.json").is_file()}
        # Third-party-only plugins (no Claude manifest) are not in the Claude catalog.
        third_party = {n for n, entry in c_entries.items()
                       if not (ROOT / entry["source"]["path"] / ".claude-plugin").exists()}
        self.assertEqual(set(c_entries) - third_party, set(a_entries) - mods)
        self.assertEqual(c_entries[NAME]["source"], {"source": "local", "path": f"./plugins/{NAME}"})
        self.assertEqual(a_entries[NAME]["source"], f"./plugins/{NAME}")
        version = read_json(PLUGIN / ".codex-plugin/plugin.json")["version"]
        self.assertEqual(a_entries[NAME]["version"], version)
        self.assertEqual(claude["metadata"]["version"], "1.3.0")

    def test_manifests_resolve_the_same_skill_directory(self):
        manifests = [read_json(PLUGIN / folder / "plugin.json")
                     for folder in (".claude-plugin", ".codex-plugin")]
        self.assertEqual(manifests[0]["version"], manifests[1]["version"])
        for manifest in manifests:
            self.assertEqual(manifest["name"], NAME)
            self.assertRegex(manifest["version"], r"^\d+\.\d+\.\d+$")
            path = manifest["skills"]
            self.assertTrue(path.startswith("./"))
            self.assertNotIn("..", Path(path).parts)
            self.assertEqual((PLUGIN / path).resolve(), SKILL.parent.resolve())
        prompts = manifests[1]["interface"]["defaultPrompt"]
        self.assertIsInstance(prompts, list)
        self.assertTrue(prompts)
        self.assertTrue(all(isinstance(prompt, str) and prompt.strip() for prompt in prompts))
        antigravity = read_json(PLUGIN / "plugin.json")
        self.assertEqual(set(antigravity), {"name", "description"})
        self.assertEqual(antigravity["name"], NAME)
        self.assertEqual(list(SKILL.parent.glob("*/SKILL.md")), [SKILL / "SKILL.md"])

    def test_muse_native_skill_map_matches_shared_source(self):
        manifest = read_json(PLUGIN / ".muse-plugin/plugin.json")
        self.assertEqual(manifest["schemaVersion"], 1)
        self.assertEqual(manifest["name"], NAME)
        self.assertEqual(manifest["version"], read_json(PLUGIN / ".codex-plugin/plugin.json")["version"])
        self.assertEqual(manifest["compat"], {"source": "native", "manifestDir": ".muse-plugin"})
        self.assertEqual(manifest["capabilities"]["skills"], [{"id": NAME, "path": f"skills/{NAME}/SKILL.md"}])

    def test_skill_discovery_metadata_is_present(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        header = text.split("---\n", 2)[1]
        fields = dict(line.split(": ", 1) for line in header.strip().splitlines())
        self.assertEqual(set(fields), {"name", "description"})
        self.assertEqual(fields["name"], SKILL.name)
        self.assertGreater(len(fields["description"]), 10)
        self.assertLessEqual(len(fields["description"]), 200)
        metadata = (SKILL / "agents/openai.yaml").read_text(encoding="utf-8")
        self.assertIn("$tr-payment-checker", metadata)

    def test_references_are_self_contained(self):
        links = list(relative_links(SKILL))
        self.assertTrue(links)
        for document, target in links:
            with self.subTest(document=document.relative_to(SKILL), target=target):
                self.assertTrue(target.is_relative_to(SKILL.resolve()))
                self.assertTrue(target.is_file(), f"Missing local reference from {document}: {target}")

    def test_supplied_source_bytes_match_integrity_record(self):
        refs = SKILL / "references"
        manifest = read_json(refs / "SOURCE_MANIFEST.json")
        paths = [entry["path"] for entry in manifest["files"]]
        self.assertEqual(len(paths), len(set(paths)))
        self.assertEqual(set(paths), {"AUDIT_REPORT_GUIDE.md", "TURKEY_PAYMENT_INTEGRATION_CHECKLIST.md",
                                     "PROVIDER_SOURCES.md", "REGULATORY_SOURCES.md"})
        for entry in manifest["files"]:
            path = (refs / entry["path"]).resolve()
            self.assertTrue(path.is_relative_to(refs.resolve()))
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), entry["sha256"], entry["path"])

    def test_standalone_install_preserves_resources_and_refuses_overwrite(self):
        spec = importlib.util.spec_from_file_location("payment_skill_installer", ROOT / "scripts/install_skill.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory() as directory:
            target = installer.install(NAME, directory)
            expected = {p.relative_to(SKILL): p.read_bytes() for p in SKILL.rglob("*") if p.is_file()}
            actual = {p.relative_to(target): p.read_bytes() for p in target.rglob("*") if p.is_file()}
            self.assertEqual(expected, actual)
            for document, resolved in relative_links(target):
                self.assertTrue(resolved.is_relative_to(target.resolve()), str(document))
                self.assertTrue(resolved.is_file(), str(document))
            with self.assertRaises(FileExistsError):
                installer.install(NAME, directory)

    def test_report_template_has_two_complete_sections(self):
        text = (SKILL / "assets/report-template.tr.md").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"^## (.+)$", text, re.MULTILINE),
                         ["1. Kod sorunları", "2. Proje yöneticisi incelemesi"])
        for label in ("Öncelik", "Problem ve etki", "Kanıt", "Yeniden üretim veya doğrulama",
                      "Beklenen / gerçekleşen", "Önerilen düzeltme", "Kabul ölçütleri",
                      "Mevcut durum", "İnceleme nedeni", "Gereken karar", "Önerilen yön", "Etkilenen alanlar"):
            self.assertIn(f"**{label}:**", text)

    def test_evaluation_inputs_are_not_claimed_as_executed(self):
        suite = read_json(SKILL / "evals/cases.json")
        self.assertEqual(suite["status"], "not_run")
        self.assertEqual(len(suite["cases"]), len({case["id"] for case in suite["cases"]}))
        self.assertEqual({case["should_trigger"] for case in suite["cases"]}, {True, False})
        for case in suite["cases"]:
            self.assertTrue(case["prompt"].strip())
            self.assertTrue(case["expected"])
            self.assertNotIn("passed", case)
            for path in case.get("references", []):
                resolved = (SKILL / path).resolve()
                self.assertTrue(resolved.is_relative_to(SKILL.resolve()))
                self.assertTrue(resolved.is_file())

    def test_instruction_package_has_no_automatic_execution_hooks(self):
        for folder in (".claude-plugin", ".codex-plugin"):
            manifest = read_json(PLUGIN / folder / "plugin.json")
            self.assertNotIn("hooks", manifest)
            self.assertNotIn("mcpServers", manifest)
        self.assertFalse((PLUGIN / "hooks.json").exists())
        self.assertFalse((PLUGIN / "hooks").exists())
        self.assertFalse((SKILL / "scripts").exists())


if __name__ == "__main__":
    unittest.main()
