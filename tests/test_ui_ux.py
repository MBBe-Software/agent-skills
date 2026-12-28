import base64
import copy
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/ui-ux"
SCRIPT = PLUGIN / "skills/ui-ux-auditor/scripts/audit_ui.py"
spec = importlib.util.spec_from_file_location("audit_ui", SCRIPT)
audit_ui = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit_ui)
render, initialize = audit_ui.render, audit_ui.initialize
REPO = "example/app"


class AuditCase(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.out = self.root / "audit"
        (self.out / "captures").mkdir(parents=True)
        self.configure({"issues": {"repo": REPO}})
        (self.root / "login.tsx").write_text("export const label = 'Login'\n")
        self.image = self.out / "captures/login.png"
        self.image.write_bytes(base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8"
            "/x8AAwMCAO+jRZkAAAAASUVORK5CYII="))
        self.scope = dict(brief="Review login", targets={"login": "Web login TR"})
        self.item = dict(code=["login.tsx:1"], captures=["login.png"])
        self.finding = dict(id="login-copy", title="Translate login", target="login",
                            source="login.tsx:1", cause="Literal", repro="Open login",
                            actual="English", expected="Turkish", impact="Confusing",
                            fix="Use catalog", check="Turkish label", severity="minor",
                            area="forms", verified=True)
        self.review = dict(reviews={"login": self.item}, findings=[self.finding], expansions=[])

    def configure(self, config):
        base = self.root / "ui-ux-audits"
        base.mkdir(exist_ok=True)
        (base / "config.json").write_text(json.dumps(config))

    def run_audit(self):
        return render(self.scope, self.review, self.root, self.out)


class AuditTest(AuditCase):
    def test_isolation_and_rerun(self):
        original = self.run_audit()
        extra = dict(self.finding, id="register", title="Registration", target="register",
                     verified=False)
        self.review["expansions"].append(extra)
        result = self.run_audit()
        self.assertEqual(result["issues"], original["issues"])
        self.assertEqual(result["coverage"], 100)
        self.assertFalse(result["provisional"])
        for name in ("task-list.md", "audit-report.md"):
            self.assertNotIn("Registration", (self.out / name).read_text())
        expansion = (self.out / "scope-expansion.md").read_text()
        self.assertIn("Registration", expansion)
        self.assertNotIn("- [ ]", expansion)
        self.assertEqual(result["expansions"][0]["labels"],
                         ["ui:minor", "area:forms", "scope-expansion"])
        self.assertIn("audit:verified", result["issues"][0]["labels"])
        self.assertEqual(result, self.run_audit())
        self.finding["url"] = f"https://github.com/{REPO}/issues/100"
        self.run_audit()
        self.assertIn(self.finding["url"], (self.out / "task-list.md").read_text())

    def test_missing_evidence_is_reported(self):
        self.image.unlink()
        result = self.run_audit()
        self.assertTrue(result["provisional"])
        self.assertEqual(result["coverage"], 0)
        self.assertEqual(result["issues"][0]["status"], "Unverified")
        self.assertNotIn("audit:verified", result["issues"][0]["labels"])

    def test_any_one_kind_of_evidence_covers_a_target(self):
        for entry in ({"code": ["login.tsx:1"]}, {"code": ["login.tsx"]}, {"captures": ["login.png"]},
                      {"observations": ["Chrome: Tab reaches the button"]}):
            self.review["reviews"] = {"login": entry}
            self.assertEqual(self.run_audit()["coverage"], 100, entry)
        for entry in ({}, {"captures": []}, {"observations": ["Seen"], "captures": ["gone.png"]}):
            self.review["reviews"] = {"login": entry}
            self.assertEqual(self.run_audit()["coverage"], 0, entry)
        for entry in ({"observations": [""]}, {"screenshots": ["login.png"]}):
            self.review["reviews"] = {"login": entry}
            with self.assertRaises(ValueError):
                self.run_audit()

    def test_audit_without_source_access(self):
        self.review["reviews"] = {"login": {"captures": ["login.png"]}}
        del self.finding["source"], self.finding["cause"]
        draft = self.run_audit()["issues"][0]
        self.assertEqual(draft["status"], "Verified")
        self.assertIn("Not determined", draft["body"])
        self.finding["source"] = "gone.tsx:1"
        self.assertEqual(self.run_audit()["issues"][0]["status"], "Unverified")

    def test_capture_formats(self):
        pad = b"\0" * 24
        for header in (b"\xff\xd8\xff\xe0", b"RIFF\0\0\0\0WEBP", b"GIF89a", b"\0\0\0\x20ftypisom", b"\x1aE\xdf\xa3"):
            self.image.write_bytes(header + pad)
            self.assertEqual(self.run_audit()["coverage"], 100, header)
        for content in (b"", b"<html>" + pad, b"RIFF\0\0\0\0WAVE" + pad):
            self.image.write_bytes(content)
            self.assertEqual(self.run_audit()["coverage"], 0, content)

    def test_boundaries(self):
        self.run_audit()
        original = copy.deepcopy(self.review)
        self.review["findings"].append(self.finding)
        with self.assertRaises(ValueError):
            self.run_audit()
        self.review = original
        self.review["findings"][0]["target"] = "register"
        with self.assertRaises(ValueError):
            self.run_audit()
        self.review["findings"].clear()
        self.scope["targets"]["register"] = "Registration"
        with self.assertRaises(ValueError):
            self.run_audit()

    def test_truncated_header(self):
        self.image.write_bytes(self.image.read_bytes()[:16])
        self.assertEqual(self.run_audit()["coverage"], 0)

    def test_invalid_evidence(self):
        self.item["code"] = ["login.tsx:2"]
        self.assertEqual(self.run_audit()["coverage"], 0)
        self.item["captures"] = ["../login.png"]
        with self.assertRaises(ValueError):
            self.run_audit()

    def test_handoff(self):
        out = initialize(self.root, "auth-login", self.scope)
        self.assertEqual(out.name, "001-auth-login")
        self.assertEqual(initialize(self.root, "listing", self.scope).name, "002-listing")
        for phase in ("before", "after"):
            (out / "captures" / phase / "login.png").write_bytes(self.image.read_bytes())
        self.item["captures"] = ["before/login.png"]
        render(self.scope, self.review, self.root, out, phase="before")
        with self.assertRaises(ValueError):
            render(self.scope, self.review, self.root, out, phase="before")
        self.item["captures"] = ["after/login.png"]
        render(self.scope, self.review, self.root, out, phase="after")
        self.assertEqual(len(list((out / "history").glob("after-*.json"))), 1)
        self.review["findings"].clear()
        with self.assertRaises(ValueError):
            render(self.scope, self.review, self.root, out)

    @patch.object(audit_ui.subprocess, "run")
    def test_gh_sync(self, gh):
        def synced():
            return render(self.scope, self.review, self.root, self.out, sync=True)["issues"][0]
        self.finding["url"] = f"https://github.com/{REPO}/issues/123"
        data = dict(url=self.finding["url"], state="CLOSED", stateReason="COMPLETED",
                    labels=[dict(name=name) for name in self.run_audit()["issues"][0]["labels"]])
        gh.return_value.stdout = json.dumps(data)
        self.assertFalse(synced()["done"])
        self.finding["resolution"] = dict(revision="abc1234", test="Replayed", passed=True,
                                          after="after/login.png")
        (self.out / "captures/after/login.png").write_bytes(self.image.read_bytes())
        self.assertTrue(synced()["done"])
        self.assertTrue(self.run_audit()["issues"][0]["done"])
        self.assertIn("[x]", (self.out / "task-list.md").read_text())
        data["state"] = "OPEN"
        gh.return_value.stdout = json.dumps(data)
        self.assertFalse(synced()["done"])
        data["labels"].append(dict(name="scope-expansion"))
        gh.return_value.stdout = json.dumps(data)
        self.assertEqual(synced()["github"]["state"], "CONFLICT")
        self.assertNotIn("Translate login", (self.out / "task-list.md").read_text())
        gh.side_effect = OSError()
        self.assertEqual(synced()["github"]["state"], "UNKNOWN")
        self.assertNotIn("Translate login", (self.out / "task-list.md").read_text())
        for call in gh.call_args_list:
            self.assertEqual(call.args[0][:3], ["gh", "issue", "view"])

    def test_cli_dry_run(self):
        for name, data in (("scope", self.scope), ("review", self.review)):
            (self.root / name).write_text(json.dumps(data))
        subprocess.run([sys.executable, str(SCRIPT),
                        "scope", "review", "--out", "audit", "--dry-run"],
                       cwd=self.root, check=True, env={"PATH": ""})
        result = json.loads((self.out / "audit-results.json").read_text())
        self.assertEqual(result["coverage"], 100)


class ProjectConfigTest(AuditCase):
    """Settings that come from the project, not the script."""

    def test_local_mode_needs_no_issue_tracker(self):
        self.configure({})
        self.assertFalse(self.run_audit()["issues"][0]["done"])
        self.finding["resolution"] = dict(test="Replayed", passed=True, after="after/login.png")
        self.assertFalse(self.run_audit()["issues"][0]["done"], "missing capture must not count")
        (self.out / "captures/after/login.png").write_bytes(self.image.read_bytes())
        self.assertTrue(self.run_audit()["issues"][0]["done"])
        self.assertIn("uncommitted", (self.out / "task-list.md").read_text())
        self.assertTrue(self.run_audit()["issues"][0]["done"], "a rerun keeps it done")
        self.finding["resolution"]["passed"] = False
        self.assertFalse(self.run_audit()["issues"][0]["done"])

    def test_other_trackers_are_linked_not_read(self):
        (self.out / "captures/after").mkdir()
        (self.out / "captures/after/login.png").write_bytes(self.image.read_bytes())
        for config in ({}, {"issues": {"repo": REPO}}):
            self.configure(config)
            (self.out / "audit-results.json").unlink(missing_ok=True)
            self.finding.pop("resolution", None)
            self.finding["url"] = "https://example.atlassian.net/browse/APP-12"
            draft = self.run_audit()["issues"][0]
            self.assertEqual((draft["github"]["state"], draft["done"]), ("LINKED", False))
            self.finding["resolution"] = dict(test="Replayed", passed=True, after="after/login.png")
            with patch.object(audit_ui.subprocess, "run") as gh:
                result = render(self.scope, self.review, self.root, self.out, sync=True)
            gh.assert_not_called()
            self.assertTrue(result["issues"][0]["done"])
        for bad in ("APP-12", "https://github.com/other/app/issues/1", f"https://github.com/{REPO}/pull/1"):
            (self.out / "audit-results.json").unlink(missing_ok=True)
            self.finding["url"] = bad
            with self.assertRaises(ValueError):
                self.run_audit()

    def test_only_non_visual_fixes_skip_the_after_capture(self):
        self.configure({})
        self.finding["resolution"] = dict(revision="build 42", test="Screen reader announces it", passed=True)
        with self.assertRaises(ValueError):
            self.run_audit()
        self.finding["visual"] = False
        self.assertTrue(self.run_audit()["issues"][0]["done"])
        self.assertIn("build 42", (self.out / "task-list.md").read_text())

    def test_custom_severities_and_areas(self):
        self.configure({"severities": ["P0", "P1"], "areas": ["checkout"],
                        "issues": {"severity_prefix": "", "expansion_label": "later"}})
        with self.assertRaises(ValueError):
            self.run_audit()
        self.finding.update(severity="P1", area="checkout")
        first = dict(self.finding, id="second", severity="P0")
        self.review["findings"].append(first)
        self.review["expansions"].append(dict(self.finding, id="extra", target="other", verified=False))
        result = self.run_audit()
        self.assertEqual([d["id"] for d in result["issues"]], ["second", "login-copy"])
        self.assertEqual(result["expansions"][0]["labels"], ["P1", "area:checkout", "later"])
        self.finding["area"] = "forms"
        with self.assertRaises(ValueError):
            self.run_audit()

    def test_bad_config_is_rejected(self):
        for bad in ({"severity": ["x"]}, {"issues": {"repository": "a/b"}}, {"severities": []},
                    {"issues": {"repo": "https://github.com/a/b"}}):
            self.configure(bad)
            with self.assertRaises(ValueError):
                self.run_audit()

    def test_setup_keeps_existing_files(self):
        config = self.root / "ui-ux-audits/config.json"
        before = config.read_text()
        subprocess.run([sys.executable, str(SCRIPT), "--setup"], cwd=self.root, check=True, capture_output=True)
        self.assertEqual(config.read_text(), before)
        self.assertIn("## Surfaces", (self.root / "ui-ux-audits/PROJECT.md").read_text())
        config.unlink()
        subprocess.run([sys.executable, str(SCRIPT), "--setup"], cwd=self.root, check=True, capture_output=True)
        self.assertEqual(audit_ui.load_config(self.root), audit_ui.DEFAULTS)


class PackageTest(unittest.TestCase):
    def test_relative_links_resolve(self):
        for path in PLUGIN.rglob("*.md"):
            for link in re.findall(r"\]\((?!https?:|#)([^)#]+)", path.read_text(encoding="utf-8")):
                self.assertTrue((path.parent / link).exists(), f"{path}: {link}")

    def test_no_machine_paths(self):
        pattern = re.compile(r"/Users/|/home/", re.I)
        for path in PLUGIN.rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts:
                self.assertIsNone(pattern.search(path.read_text(encoding="utf-8")), str(path))


if __name__ == "__main__":
    unittest.main()
