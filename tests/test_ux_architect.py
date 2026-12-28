#!/usr/bin/env python3
"""Comprehensive automated test suite for ux_vault.py and constitution parity."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
PLUGIN_ROOT = ROOT / "plugins" / "ux-architect"
CORE_DIR = PLUGIN_ROOT / "skills" / "ux-core"
SCRIPT_DIR = CORE_DIR / "scripts"
CLI_PATH = SCRIPT_DIR / "ux_vault.py"
CATALOG_PATH = SCRIPT_DIR / "rules_catalog.json"
CONSTITUTION_PATH = CORE_DIR / "references" / "constitution.md"
RULES_DIR = CORE_DIR / "references" / "rules"


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CLI_PATH), *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestConstitutionParity(unittest.TestCase):
    def test_catalog_is_built_from_rule_markdown(self) -> None:
        """The Markdown rule files are the single source; the committed catalog must match them."""
        check = subprocess.run(
            [sys.executable, str(SCRIPT_DIR / "build_catalog.py"), "--check"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

        catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        rules = catalog["rules"]
        self.assertEqual(len(rules), 116)
        self.assertEqual(len({r["id"] for r in rules}), 116)
        md_ids = set()
        for path in RULES_DIR.glob("d*.md"):
            md_ids.update(re.findall(r"^### ((?:UX|GOV)-\d{3}) — ", path.read_text(encoding="utf-8"), re.MULTILINE))
        self.assertEqual(md_ids, {r["id"] for r in rules})

        for rule in rules:
            rid = rule["id"]
            self.assertIn(rule["strictness"], ("Must", "Contextual"), rid)
            self.assertIn(rule["evidence"], ("code", "render", "interaction"), rid)
            self.assertIn(rule["default_severity"], ("P0", "P1", "P2", "P3"), rid)
            self.assertTrue(rule["statement"].strip(), f"{rid} has no statement")
            self.assertGreater(len(rule["why"].split()), 7, f"{rid} needs a real reason, not a stub")
            if rid.startswith("GOV-"):
                self.assertEqual(rule["part"], "part2-governance")
                self.assertEqual(rule["division"], "D5")
            else:
                self.assertEqual(rule["part"], "part1-product")

    def test_rules_show_returns_text_and_reason(self) -> None:
        shown = json.loads(run_cli("rules", "show", "UX-039", "--json").stdout)["rule"]
        self.assertIn("paste", shown["statement"])
        self.assertTrue(shown["why"])
        text = run_cli("rules", "show", "UX-039").stdout
        self.assertIn("Why:", text)
        self.assertIn("Evidence needed: code", text)
        full = run_cli("rules", "list", "--division", "D5", "--full").stdout
        self.assertEqual(full.count("Why:"), 15)
        render_only = json.loads(run_cli("rules", "list", "--evidence", "render", "--json").stdout)
        self.assertTrue(render_only["count"])
        self.assertTrue(all(r["evidence"] == "render" for r in render_only["rules"]))

    def test_archetype_matrix_parity_and_governance_isolation(self) -> None:
        catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        md_text = CONSTITUTION_PATH.read_text(encoding="utf-8")

        # No redundant ["All", ...] archetype lists
        for rule in catalog["rules"]:
            if "All" in rule["archetypes"]:
                self.assertEqual(
                    rule["archetypes"],
                    ["All"],
                    f"Redundant archetype tags alongside 'All' on {rule['id']}: {rule['archetypes']}",
                )

        # Every rule cited in the Screen Archetype Multiplier Matrix must be returned by `rules list --archetype`
        matrix_section = md_text.split("## Archetype matrix")[1].split("## Strictness and severity")[0]
        for line in matrix_section.splitlines():
            if not line.startswith("| `"):
                continue
            cols = [c.strip() for c in line.strip("|").split("|")]
            arch = cols[0].strip("`")
            queried = json.loads(run_cli("rules", "list", "--archetype", arch, "--json").stdout)
            queried_ids = {r["id"] for r in queried["rules"]}
            for m in re.finditer(r"`((?:UX|GOV)-\d{3})`(?:[–-]`((?:UX|GOV)-\d{3})`)?", cols[2]):
                start, end = m.group(1), m.group(2)
                if end:
                    prefix, s_num = start.split("-")
                    _, e_num = end.split("-")
                    expanded = [f"{prefix}-{n:03d}" for n in range(int(s_num), int(e_num) + 1)]
                else:
                    expanded = [start]
                for rid in expanded:
                    self.assertIn(
                        rid,
                        queried_ids,
                        f"Matrix archetype `{arch}` cites {rid}, but `rules list --archetype {arch}` omitted it",
                    )

        # `--archetype Governance` must stay isolated to the 8 Part II Governance rules
        gov_only = json.loads(run_cli("rules", "list", "--archetype", "Governance", "--json").stdout)
        self.assertEqual(gov_only["count"], 8)
        self.assertTrue(all(r["part"] == "part2-governance" for r in gov_only["rules"]))


class TestUxVaultCLI(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "sample-app"
        self.repo.mkdir()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_init_default_and_gitignore_policy(self) -> None:
        res = run_cli(
            "init",
            "--repo",
            str(self.repo),
            "--project-name",
            "Sample App",
            "--stack",
            "React + Vite",
            "--language",
            "tr",
            "--json",
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertFalse(data["repo_gitignore_updated"])
        self.assertFalse((self.repo / ".gitignore").exists())

        vault = self.repo / ".ui_audit"
        for rel in (
            ".gitignore",
            ".obsidian/app.json",
            ".obsidian/core-plugins.json",
            ".obsidian/graph.json",
            ".state/audit_state.json",
            "00_Home.md",
            "00_Mindmap.md",
            "00_Mindmap.canvas",
            "01_Inventory/_Index.md",
            "02_Issues/_Index.md",
            "03_Tracker/_Index.md",
            "03_Tracker/Resolution_Board.md",
            "03_Tracker/Fix_Log.md",
            "04_Rules_And_Divisions/_Index.md",
            "04_Rules_And_Divisions/D1_IA_Flow_Onboarding_PowerUser.md",
            "04_Rules_And_Divisions/D5_Accessibility_Governance.md",
        ):
            self.assertTrue((vault / rel).is_file(), f"Missing {rel}")

        # Validate empty freshly initialized vault
        val = run_cli("validate", "--repo", str(self.repo), "--json")
        self.assertEqual(val.returncode, 0, val.stdout + val.stderr)
        val_data = json.loads(val.stdout)
        self.assertTrue(val_data["ok"])
        self.assertEqual(val_data["errors"], [])

        # Re-init without --force/--update must fail
        dup = run_cli("init", "--repo", str(self.repo))
        self.assertEqual(dup.returncode, 1)

        # --update + --gitignore updates cleanly & idempotently
        (self.repo / ".gitignore").write_text("node_modules/\n", encoding="utf-8")
        upd = run_cli(
            "init",
            "--repo",
            str(self.repo),
            "--project-name",
            "Sample App v2",
            "--update",
            "--gitignore",
            "--json",
        )
        self.assertEqual(upd.returncode, 0, upd.stderr)
        upd_data = json.loads(upd.stdout)
        self.assertTrue(upd_data["repo_gitignore_updated"])
        # Omitted --stack and --language MUST be preserved during --update
        self.assertEqual(upd_data["project"]["name"], "Sample App v2")
        self.assertEqual(upd_data["project"]["stack"], "React + Vite")
        self.assertEqual(upd_data["project"]["working_language"], "tr")
        gi_text = (self.repo / ".gitignore").read_text(encoding="utf-8")
        self.assertEqual(gi_text, "node_modules/\n.ui_audit/\n")

        # Second --gitignore call is idempotent
        upd2 = run_cli("init", "--repo", str(self.repo), "--update", "--gitignore", "--json")
        self.assertEqual(upd2.returncode, 0)
        self.assertFalse(json.loads(upd2.stdout)["repo_gitignore_updated"])
        self.assertEqual((self.repo / ".gitignore").read_text(encoding="utf-8"), "node_modules/\n.ui_audit/\n")

    def test_rules_queries(self) -> None:
        all_rules = json.loads(run_cli("rules", "list", "--json").stdout)
        self.assertEqual(all_rules["count"], 116)

        gov = json.loads(run_cli("rules", "list", "--part", "part2-governance", "--json").stdout)
        self.assertEqual(gov["count"], 8)

        d5 = json.loads(run_cli("rules", "list", "--division", "D5", "--json").stdout)
        self.assertEqual(d5["count"], 15)

        auth = json.loads(run_cli("rules", "list", "--archetype", "Auth", "--json").stdout)
        ids = {r["id"] for r in auth["rules"]}
        self.assertIn("UX-039", ids)
        self.assertIn("UX-001", ids)  # [All] rule included

        shown = json.loads(run_cli("rules", "show", "UX-039", "--json").stdout)
        self.assertEqual(shown["rule"]["division"], "D2")

        bad = run_cli("rules", "show", "UX-999")
        self.assertEqual(bad.returncode, 1)

    def test_full_audit_fix_lifecycle_and_validation(self) -> None:
        self.assertEqual(
            run_cli("init", "--repo", str(self.repo), "--project-name", "Örnek (Demo)", "--language", "tr").returncode,
            0,
        )

        # Add pages including Turkish Unicode & special chars
        p1 = run_cli(
            "page",
            "add",
            "--repo",
            str(self.repo),
            "--name",
            "Giriş & Kayıt Ekranı",
            "--route",
            "/auth/login",
            "--archetypes",
            "Auth,Form/Flow,Mobile",
            "--frequency",
            "medium",
            "--environment",
            "both",
            "--files",
            "src/pages/LoginPage.tsx",
            "--states",
            "default,loading,error",
            "--evidence",
            "live-verified",
            "--json",
        )
        self.assertEqual(p1.returncode, 0, p1.stderr)
        p1_data = json.loads(p1.stdout)
        self.assertEqual(p1_data["id"], "PG-001")
        self.assertEqual(p1_data["slug"], "giris-kayit-ekrani")

        # Batch page import with dedupe
        pages_file = Path(self.tmp.name) / "pages.json"
        pages_file.write_text(
            json.dumps(
                {
                    "pages": [
                        {
                            "name": "Giriş Duplicate",
                            "route": "/auth/login",
                            "archetypes": ["Auth"],
                        },
                        {
                            "name": "Rezervasyon Yönetimi [Ops]",
                            "route": "/ops/bookings",
                            "archetypes": ["Ops/Admin", "List/Data"],
                            "frequency": "high",
                            "environment": "desktop",
                            "source_files": ["src/pages/BookingsPage.tsx"],
                            "evidence_level": "static-code",
                        },
                    ]
                }
            ),
            encoding="utf-8",
        )
        imp_p = run_cli("page", "import", "--repo", str(self.repo), "--file", str(pages_file), "--dedupe", "--json")
        self.assertEqual(imp_p.returncode, 0, imp_p.stderr)
        imp_p_data = json.loads(imp_p.stdout)
        self.assertEqual(imp_p_data["added"], ["PG-002"])
        self.assertEqual(imp_p_data["skipped"], ["PG-001"])

        # Negative validation checks on issue add
        # 1) Mixing UX-* and GOV-* rejected
        mix = run_cli(
            "issue", "add", "--repo", str(self.repo), "--page", "PG-001", "--division", "D5",
            "--severity", "P2", "--title", "Mixed", "--rules", "UX-102,GOV-001",
            "--evidence", "static-code", "--evidence-detail", "x:1", "--summary", "s", "--recommendation", "r",
        )
        self.assertEqual(mix.returncode, 1)

        # 2) Governance rule assigned to D1 rejected
        wrong_gov_div = run_cli(
            "issue", "add", "--repo", str(self.repo), "--page", "GLOBAL", "--division", "D1",
            "--severity", "P2", "--title", "Missing DESIGN.md", "--rules", "GOV-001",
            "--evidence", "static-code", "--evidence-detail", "repo root", "--summary", "s", "--recommendation", "r",
        )
        self.assertEqual(wrong_gov_div.returncode, 1)

        # 3) Rule division mismatch rejected
        wrong_div = run_cli(
            "issue", "add", "--repo", str(self.repo), "--page", "PG-001", "--division", "D1",
            "--severity", "P1", "--title", "Paste blocked", "--rules", "UX-039",
            "--evidence", "static-code", "--evidence-detail", "Login.tsx:10", "--summary", "s", "--recommendation", "r",
        )
        self.assertEqual(wrong_div.returncode, 1)

        # 4) Unknown page rejected
        bad_page = run_cli(
            "issue", "add", "--repo", str(self.repo), "--page", "PG-999", "--division", "D2",
            "--severity", "P1", "--title", "Paste blocked", "--rules", "UX-039",
            "--evidence", "static-code", "--evidence-detail", "Login.tsx:10", "--summary", "s", "--recommendation", "r",
        )
        self.assertEqual(bad_page.returncode, 1)

        # Batch import issues across divisions, including Part II Governance and GLOBAL
        issues_file = Path(self.tmp.name) / "findings.json"
        issues_file.write_text(
            json.dumps(
                {
                    "issues": [
                        {
                            "page_id": "PG-001",
                            "division": "D2",
                            "severity": "P1",
                            "title": "Şifre alanında yapıştırma (paste) engellenmiş",
                            "rules": ["UX-039"],
                            "evidence_level": "live-verified",
                            "evidence_detail": "src/pages/LoginPage.tsx:44 prevents paste",
                            "source_files": ["src/pages/LoginPage.tsx"],
                            "summary": "Password managers fail on login screen.",
                            "recommendation": "Remove onPaste preventDefault and set autoComplete='current-password'.",
                        },
                        {
                            "page_id": "PG-002",
                            "division": "D1",
                            "severity": "P2",
                            "title": "Günde 50 kez kullanılan ekranda 4 adımlı wizard",
                            "rules": ["UX-011", "UX-012"],
                            "evidence_level": "static-code",
                            "evidence_detail": "src/pages/BookingsPage.tsx:18 forces stepper",
                            "source_files": ["src/pages/BookingsPage.tsx"],
                            "summary": "High-frequency ops clerk slowed down by multi-step wizard.",
                            "recommendation": "Provide single-screen fast-entry with Save & Add Another.",
                        },
                        {
                            "page_id": "GLOBAL",
                            "division": "D5",
                            "severity": "P0",
                            "title": "Modal dialog traps keyboard without Escape close",
                            "rules": ["UX-102", "UX-103"],
                            "evidence_level": "live-verified",
                            "evidence_detail": "src/shared/Modal.tsx:72 ignores Escape and loses focus return",
                            "source_files": ["src/shared/Modal.tsx"],
                            "summary": "Keyboard users cannot exit dialogs.",
                            "recommendation": "Handle Escape and restore focus to trigger element.",
                        },
                        {
                            "page_id": "GLOBAL",
                            "division": "D5",
                            "severity": "P1",
                            "title": "Repository lacks DESIGN.md screen contracts",
                            "rules": ["GOV-001"],
                            "evidence_level": "static-code",
                            "evidence_detail": "No DESIGN.md found at repository root",
                            "summary": "Screens are implemented without a written composition contract.",
                            "recommendation": "Author DESIGN.md before building new screens.",
                        },
                    ]
                }
            ),
            encoding="utf-8",
        )
        imp_i = run_cli("issue", "import", "--repo", str(self.repo), "--file", str(issues_file), "--dedupe", "--json")
        self.assertEqual(imp_i.returncode, 0, imp_i.stderr)
        self.assertEqual(len(json.loads(imp_i.stdout)["added"]), 4)

        # Re-importing with --dedupe skips all 4
        imp_i2 = run_cli("issue", "import", "--repo", str(self.repo), "--file", str(issues_file), "--dedupe", "--json")
        self.assertEqual(imp_i2.returncode, 0)
        imp_i2_data = json.loads(imp_i2.stdout)
        self.assertEqual(imp_i2_data["added"], [])
        self.assertEqual(len(imp_i2_data["skipped"]), 4)

        # Check priority ordering: P0 Product UX (ISS-003) comes first!
        nxt1 = json.loads(run_cli("issue", "next", "--repo", str(self.repo), "--json").stdout)
        self.assertEqual(nxt1["next"]["id"], "ISS-003")
        self.assertEqual(nxt1["next"]["part"], "part1-product")

        # Mark ISS-001 in_progress -> in_progress resumes first before open P0
        self.assertEqual(
            run_cli("issue", "update", "--repo", str(self.repo), "--id", "ISS-001", "--status", "in_progress").returncode,
            0,
        )
        nxt2 = json.loads(run_cli("issue", "next", "--repo", str(self.repo), "--json").stdout)
        self.assertEqual(nxt2["next"]["id"], "ISS-001")

        # Refuses verified without --verification-evidence
        bad_verify = run_cli("issue", "update", "--repo", str(self.repo), "--id", "ISS-001", "--status", "verified")
        self.assertEqual(bad_verify.returncode, 1)

        # Succeeds verified with evidence + commit + related link
        ok_verify = run_cli(
            "issue",
            "update",
            "--repo",
            str(self.repo),
            "--id",
            "ISS-001",
            "--status",
            "verified",
            "--verification-evidence",
            "Playwright paste test passed on mobile (390px) & desktop (1440px)",
            "--verification-level",
            "live-verified",
            "--commit",
            "a1b2c3d",
            "--files-changed",
            "src/pages/LoginPage.tsx",
            "--related-add",
            "ISS-003",
            "--json",
        )
        self.assertEqual(ok_verify.returncode, 0, ok_verify.stderr)

        # Check status separates Part I and Part II accurately
        status_data = json.loads(run_cli("status", "--repo", str(self.repo), "--json").stdout)
        p1_stat = status_data["metrics"]["by_part"]["part1-product"]
        p2_stat = status_data["metrics"]["by_part"]["part2-governance"]
        self.assertEqual(p1_stat["total"], 3)
        self.assertEqual(p1_stat["verified"], 1)
        self.assertEqual(p1_stat["open"], 2)
        self.assertEqual(p2_stat["total"], 1)
        self.assertEqual(p2_stat["open"], 1)

        # Check Canvas node color turned green ("4") for verified ISS-001
        canvas = json.loads((self.repo / ".ui_audit" / "00_Mindmap.canvas").read_text(encoding="utf-8"))
        iss1_node = next(n for n in canvas["nodes"] if n["id"] == "node-iss-ISS-001")
        self.assertEqual(iss1_node["color"], "4")

        # Check no non-group Canvas nodes overlap each other
        file_nodes = [n for n in canvas["nodes"] if n["type"] != "group"]
        for idx, a in enumerate(file_nodes):
            for b in file_nodes[idx + 1 :]:
                overlap_x = a["x"] < b["x"] + b["width"] and b["x"] < a["x"] + a["width"]
                overlap_y = a["y"] < b["y"] + b["height"] and b["y"] < a["y"] + a["height"]
                self.assertFalse(overlap_x and overlap_y, f"Canvas nodes overlap: {a['id']} vs {b['id']}")

        # Determinism check: second sync writes 0 files
        sync_res = json.loads(run_cli("sync", "--repo", str(self.repo), "--json").stdout)
        self.assertEqual(sync_res["sync"]["written"], 0)
        self.assertEqual(sync_res["sync"]["removed"], 0)

        # Hand-written note preservation & stale generated file pruning
        custom_note = self.repo / ".ui_audit" / "01_Inventory" / "Custom_Research_Notes.md"
        custom_note.write_text("# Custom Analyst Notes\n\nSee [[00_Home|Home]].\n", encoding="utf-8")
        # Rename PG-001 so its slug changes -> old generated file pruned, custom note kept
        upd_p = run_cli(
            "page",
            "add",
            "--repo",
            str(self.repo),
            "--id",
            "PG-001",
            "--name",
            "Sign In Screen",
            "--route",
            "/auth/login",
            "--archetypes",
            "Auth",
            "--update",
        )
        self.assertEqual(upd_p.returncode, 0, upd_p.stderr)
        self.assertFalse((self.repo / ".ui_audit" / "01_Inventory" / "PG-001_giris-kayit-ekrani.md").exists())
        self.assertTrue((self.repo / ".ui_audit" / "01_Inventory" / "PG-001_sign-in-screen.md").is_file())
        self.assertTrue(custom_note.is_file())

        # Full validation passes with 0 errors and 0 warnings
        val = run_cli("validate", "--repo", str(self.repo), "--json")
        self.assertEqual(val.returncode, 0, val.stdout + val.stderr)
        val_data = json.loads(val.stdout)
        self.assertTrue(val_data["ok"])
        self.assertEqual(val_data["errors"], [])
        self.assertEqual(val_data["warnings"], [])

        # Inject a broken wikilink into custom note -> validate MUST catch it
        custom_note.write_text("# Broken\n\nSee [[01_Inventory/Does_Not_Exist]].\n", encoding="utf-8")
        bad_val = run_cli("validate", "--repo", str(self.repo), "--json")
        self.assertEqual(bad_val.returncode, 1)
        bad_val_data = json.loads(bad_val.stdout)
        self.assertFalse(bad_val_data["ok"])
        self.assertTrue(any("Broken wikilink" in e for e in bad_val_data["errors"]))

    def test_concurrent_issue_writes_are_lock_safe(self) -> None:
        self.assertEqual(run_cli("init", "--repo", str(self.repo), "--project-name", "Concurrent").returncode, 0)
        self.assertEqual(
            run_cli("page", "add", "--repo", str(self.repo), "--name", "Home", "--route", "/").returncode,
            0,
        )

        def add_one(idx: int) -> int:
            res = run_cli(
                "issue",
                "add",
                "--repo",
                str(self.repo),
                "--page",
                "PG-001",
                "--division",
                "D1",
                "--severity",
                "P2",
                "--title",
                f"Concurrent finding {idx}",
                "--rules",
                "UX-003",
                "--evidence",
                "static-code",
                "--evidence-detail",
                f"Home.tsx:{idx}",
                "--summary",
                f"Summary {idx}",
                "--recommendation",
                f"Fix {idx}",
                "--no-sync",
            )
            return res.returncode

        with ThreadPoolExecutor(max_workers=5) as pool:
            codes = list(pool.map(add_one, range(1, 11)))
        self.assertTrue(all(c == 0 for c in codes), f"Failed codes: {codes}")

        self.assertEqual(run_cli("sync", "--repo", str(self.repo)).returncode, 0)
        issues = json.loads(run_cli("issue", "list", "--repo", str(self.repo), "--json").stdout)
        self.assertEqual(issues["count"], 10)
        self.assertEqual(len({i["id"] for i in issues["issues"]}), 10)
        self.assertEqual(run_cli("validate", "--repo", str(self.repo)).returncode, 0)

    def test_edge_cases_table_integrity_and_error_paths(self) -> None:
        # Non-existent repo -> exit code 2
        missing = run_cli("status", "--repo", str(self.repo / "nope"), "--json")
        self.assertEqual(missing.returncode, 2)
        self.assertFalse(json.loads(missing.stdout)["ok"])

        # Uninitialized repo -> exit code 1
        uninit = run_cli("status", "--repo", str(self.repo), "--json")
        self.assertEqual(uninit.returncode, 1)
        self.assertFalse(json.loads(uninit.stdout)["ok"])

        # Initialize and test empty `issue next`
        self.assertEqual(
            run_cli("init", "--repo", str(self.repo), "--project-name", 'App: "Quotes" [v2] | Demo').returncode,
            0,
        )
        empty_next = json.loads(run_cli("issue", "next", "--repo", str(self.repo), "--json").stdout)
        self.assertIsNone(empty_next["next"])
        self.assertEqual(empty_next["remaining"], 0)

        # Page & issue titles with pipes, brackets, quotes, colons
        self.assertEqual(
            run_cli(
                "page", "add", "--repo", str(self.repo),
                "--name", 'Ödeme | Fatura [Mobil] "Test"', "--route", "/pay",
                "--archetypes", "Form/Flow,Mobile",
            ).returncode,
            0,
        )

        # Batch import with intra-batch cross-reference
        batch = Path(self.tmp.name) / "batch.json"
        batch.write_text(
            json.dumps(
                [
                    {
                        "id": "ISS-010",
                        "page_id": "PG-001",
                        "division": "D4",
                        "severity": "P1",
                        "title": 'Card | Border [Nested] "Overflow": Mobile',
                        "rules": ["UX-077", "UX-095"],
                        "evidence_level": "visual-only",
                        "evidence_detail": "390px screenshot shows nested borders and 18px horizontal scroll",
                        "summary": "Nested cards overflow mobile viewport.",
                        "recommendation": "Flatten card hierarchy and enforce max-width.",
                        "related_issues": ["ISS-011"],
                    },
                    {
                        "id": "ISS-011",
                        "page_id": "PG-001",
                        "division": "D3",
                        "severity": "P2",
                        "title": "Loading skeleton shifts layout (CLS > 0.2)",
                        "rules": ["UX-060"],
                        "evidence_level": "static-code",
                        "evidence_detail": "PaymentCard.tsx lacks aspect-ratio placeholder",
                        "summary": "Hero card shifts submit button on load.",
                        "recommendation": "Reserve explicit container height.",
                        "related_issues": ["ISS-010"],
                    },
                ]
            ),
            encoding="utf-8",
        )
        imp = run_cli("issue", "import", "--repo", str(self.repo), "--file", str(batch), "--json")
        self.assertEqual(imp.returncode, 0, imp.stderr)
        self.assertEqual(json.loads(imp.stdout)["added"], ["ISS-010", "ISS-011"])

        # Corrupt JSON import rejected cleanly
        bad_json = Path(self.tmp.name) / "bad.json"
        bad_json.write_text("{not json", encoding="utf-8")
        bad_imp = run_cli("issue", "import", "--repo", str(self.repo), "--file", str(bad_json), "--json")
        self.assertEqual(bad_imp.returncode, 2)
        self.assertFalse(json.loads(bad_imp.stdout)["ok"])

        # Verify Markdown table column integrity across ALL generated .md files
        vault = self.repo / ".ui_audit"
        for md_file in sorted(vault.rglob("*.md")):
            lines = md_file.read_text(encoding="utf-8").splitlines()
            expected_cols: int | None = None
            for line in lines:
                if line.startswith("|") and line.endswith("|"):
                    # Count unescaped pipes
                    unescaped = len(re.findall(r"(?<!\\)\|", line))
                    cols = unescaped - 1
                    if expected_cols is None:
                        expected_cols = cols
                    else:
                        self.assertEqual(
                            cols,
                            expected_cols,
                            f"Broken table column count in {md_file.name}: {line}",
                        )
                else:
                    expected_cols = None

        # Verify Mermaid mindmap block contains no unsafe punctuation on node lines
        mm_text = (vault / "00_Mindmap.md").read_text(encoding="utf-8")
        mm_block = re.search(r"```mermaid\n(.*?)```", mm_text, flags=re.DOTALL)
        self.assertIsNotNone(mm_block)
        for mline in mm_block.group(1).splitlines()[2:]:  # skip 'mindmap' and 'root((...))'
            for bad_ch in ('"', "'", "[", "]", "{", "}", "|", ":"):
                self.assertNotIn(bad_ch, mline, f"Unsafe Mermaid char {bad_ch!r} in line: {mline}")

        # Full validate passes
        val = run_cli("validate", "--repo", str(self.repo), "--json")
        self.assertEqual(val.returncode, 0, val.stdout + val.stderr)
        self.assertTrue(json.loads(val.stdout)["ok"])

    def test_nextjs_bracket_routes_backticks_mermaid_and_traversal_guards(self) -> None:
        self.assertEqual(
            run_cli("init", "--repo", str(self.repo), "--project-name", "NextJS %% App `v2`").returncode,
            0,
        )
        # Optional catch-all routes like [[...slug]] and backticks in routes/files must validate cleanly
        p = run_cli(
            "page",
            "add",
            "--repo",
            str(self.repo),
            "--name",
            "Docs `Catch-All` %% Page",
            "--route",
            "/docs/[[...slug]]",
            "--files",
            "src/app/docs/[[...slug]]/page.tsx,src/components/`Badge`.tsx",
            "--archetypes",
            "Detail",
            "--json",
        )
        self.assertEqual(p.returncode, 0, p.stderr)

        iss = run_cli(
            "issue",
            "add",
            "--repo",
            str(self.repo),
            "--page",
            "PG-001",
            "--division",
            "D4",
            "--severity",
            "P2",
            "--title",
            "Text overflows at 200%% scaling -- mobile header",
            "--rules",
            "UX-098",
            "--evidence",
            "static-code",
            "--evidence-detail",
            "Unquoted path src/app/docs/[[...slug]]/page.tsx:18 and quoted `src/app/docs/[[...slug]]/page.tsx`",
            "--files",
            "src/app/docs/[[...slug]]/page.tsx",
            "--summary",
            "Heading clips on 200% zoom (see [[00_Home|Home]] and array [[1, 2]]).",
            "--recommendation",
            "Allow wrapping and fluid clamp sizing.",
        )
        self.assertEqual(iss.returncode, 0, iss.stderr)

        iss_note = next((self.repo / ".ui_audit" / "02_Issues").glob("ISS-001_*.md")).read_text(encoding="utf-8")
        # Non-vault [[...slug]] in bare prose escaped cleanly for Obsidian; intentional [[00_Home|Home]] preserved
        self.assertIn(r"src/app/docs/\[\[...slug\]\]/page.tsx:18", iss_note)
        self.assertIn("`src/app/docs/[[...slug]]/page.tsx`", iss_note)
        self.assertIn("[[00_Home|Home]]", iss_note)

        # Mermaid diagram must contain zero `%` or `--` sequences that break Mermaid comments/syntax
        mm_text = (self.repo / ".ui_audit" / "00_Mindmap.md").read_text(encoding="utf-8")
        mm_block = re.search(r"```mermaid\n(.*?)```", mm_text, flags=re.DOTALL)
        self.assertIsNotNone(mm_block)
        self.assertNotIn("%", mm_block.group(1))
        self.assertNotIn("--", mm_block.group(1))
        # Markmap root sections should be direct H2 branches (no extra wrapper heading)
        self.assertIn("## 1. Specialist Divisions", mm_text)
        self.assertIn("## 2. Page Inventory & Linked Issues", mm_text)
        self.assertIn("## 3. Resolution Tracker", mm_text)

        # Inline code `[[NotALink]]` in a custom note must be ignored by validator
        custom = self.repo / ".ui_audit" / "01_Inventory" / "Route_Notes.md"
        custom.write_text("# Notes\n\nNext.js route `[[...slug]]` links to [[00_Home|Home]].\n", encoding="utf-8")
        val_ok = run_cli("validate", "--repo", str(self.repo), "--json")
        self.assertEqual(val_ok.returncode, 0, val_ok.stdout + val_ok.stderr)

        # Out-of-vault path traversal wikilink `[[../README]]` MUST be rejected
        (self.repo / "README.md").write_text("# Outside vault\n", encoding="utf-8")
        custom.write_text("# Traversal\n\nSee [[../README]].\n", encoding="utf-8")
        val_bad = run_cli("validate", "--repo", str(self.repo), "--json")
        self.assertEqual(val_bad.returncode, 1)
        self.assertTrue(any("Broken wikilink" in e for e in json.loads(val_bad.stdout)["errors"]))

    def test_fix_log_snapshots_reopen_guard_and_verification_level_enforcement(self) -> None:
        self.assertEqual(run_cli("init", "--repo", str(self.repo), "--project-name", "FixLogTest").returncode, 0)
        self.assertEqual(
            run_cli("page", "add", "--repo", str(self.repo), "--name", "Login", "--route", "/login").returncode,
            0,
        )
        # Adding an already-verified issue without --verification-level must fail
        bad_add = run_cli(
            "issue", "add", "--repo", str(self.repo), "--page", "PG-001", "--division", "D2",
            "--severity", "P1", "--status", "verified", "--title", "Missing vlevel on add",
            "--rules", "UX-039", "--evidence", "live-verified", "--evidence-detail", "Login.tsx:10",
            "--summary", "s", "--recommendation", "r", "--verification-evidence", "tested",
        )
        self.assertEqual(bad_add.returncode, 1)

        # Add two normal open issues
        self.assertEqual(
            run_cli(
                "issue", "add", "--repo", str(self.repo), "--page", "PG-001", "--division", "D2",
                "--severity", "P1", "--title", "Blocked then fixed", "--rules", "UX-039",
                "--evidence", "live-verified", "--evidence-detail", "Login.tsx:10",
                "--summary", "s", "--recommendation", "r",
            ).returncode,
            0,
        )
        self.assertEqual(
            run_cli(
                "issue", "add", "--repo", str(self.repo), "--page", "PG-001", "--division", "D1",
                "--severity", "P2", "--title", "Secondary issue", "--rules", "UX-003",
                "--evidence", "static-code", "--evidence-detail", "Login.tsx:2",
                "--summary", "s", "--recommendation", "r",
            ).returncode,
            0,
        )

        # No-op update without any flags must be refused
        self.assertEqual(run_cli("issue", "update", "--repo", str(self.repo), "--id", "ISS-001").returncode, 1)

        # Step 1: Defer ISS-001
        self.assertEqual(
            run_cli(
                "issue", "update", "--repo", str(self.repo), "--id", "ISS-001",
                "--status", "deferred", "--note", "Blocked: awaiting auth API",
            ).returncode,
            0,
        )

        # Step 2: Verify WITHOUT --verification-level must be REFUSED (must NOT fabricate live-verified!)
        no_vlevel = run_cli(
            "issue", "update", "--repo", str(self.repo), "--id", "ISS-001",
            "--status", "verified", "--verification-evidence", "Unit tests passed",
        )
        self.assertEqual(no_vlevel.returncode, 1)

        # Step 3: Verify WITH explicit static-code verification-level + commit
        self.assertEqual(
            run_cli(
                "issue", "update", "--repo", str(self.repo), "--id", "ISS-001",
                "--status", "verified", "--verification-evidence", "Unit tests passed",
                "--verification-level", "static-code", "--commit", "111aaaa",
            ).returncode,
            0,
        )

        # Step 4: Metadata-only update (--related-add) on verified issue must NOT duplicate Fix_Log rows
        self.assertEqual(
            run_cli(
                "issue", "update", "--repo", str(self.repo), "--id", "ISS-001",
                "--related-add", "ISS-002", "--note", "Linked related issue",
            ).returncode,
            0,
        )

        fix_log_1 = (self.repo / ".ui_audit" / "03_Tracker" / "Fix_Log.md").read_text(encoding="utf-8")
        log_rows_1 = [ln for ln in fix_log_1.splitlines() if ln.startswith("| `20")]
        self.assertEqual(len(log_rows_1), 2, f"Expected 2 Fix_Log rows (deferred + verified), got:\n{fix_log_1}")
        self.assertIn("`deferred` | - | - | Blocked: awaiting auth API", log_rows_1[0])
        self.assertIn("`verified` | `static-code` | `111aaaa` | Unit tests passed", log_rows_1[1])

        # Step 5: Reopen ISS-001 -> must clear stale verification fields so blind re-verify FAILS!
        self.assertEqual(
            run_cli(
                "issue", "update", "--repo", str(self.repo), "--id", "ISS-001",
                "--status", "open", "--note", "Regression found on iOS Safari",
            ).returncode,
            0,
        )
        stale_reverify = run_cli(
            "issue", "update", "--repo", str(self.repo), "--id", "ISS-001", "--status", "verified"
        )
        self.assertEqual(stale_reverify.returncode, 1)

        # Step 6: Re-verify with fresh live-verified proof & new commit
        self.assertEqual(
            run_cli(
                "issue", "update", "--repo", str(self.repo), "--id", "ISS-001",
                "--status", "verified", "--verification-evidence", "Verified on iOS Safari + desktop Playwright",
                "--verification-level", "live-verified", "--commit", "222bbbb",
            ).returncode,
            0,
        )
        fix_log_2 = (self.repo / ".ui_audit" / "03_Tracker" / "Fix_Log.md").read_text(encoding="utf-8")
        log_rows_2 = [ln for ln in fix_log_2.splitlines() if ln.startswith("| `20")]
        self.assertEqual(len(log_rows_2), 4, f"Expected 4 Fix_Log rows (defer/verify/reopen/reverify):\n{fix_log_2}")
        self.assertIn("`deferred` | - | - | Blocked: awaiting auth API", log_rows_2[0])
        self.assertIn("`verified` | `static-code` | `111aaaa` | Unit tests passed", log_rows_2[1])
        self.assertIn("`open` (reopened) | - | - | Regression found on iOS Safari", log_rows_2[2])
        self.assertIn("`verified` | `live-verified` | `222bbbb` | Verified on iOS Safari", log_rows_2[3])
        self.assertEqual(run_cli("validate", "--repo", str(self.repo)).returncode, 0)

    def test_import_wrapper_division_dedupe_integrity_and_numeric_sorting(self) -> None:
        self.assertEqual(run_cli("init", "--repo", str(self.repo), "--project-name", "BatchTest").returncode, 0)
        p1_res = json.loads(
            run_cli(
                "page", "add", "--repo", str(self.repo), "--name", "Dashboard", "--route", "/dashboard",
                "--archetypes", "Ops/Admin,List/Data", "--frequency", "high", "--environment", "desktop",
                "--files", "src/Dashboard.tsx", "--states", "default,loading,empty", "--notes", "Ops hub", "--json",
            ).stdout
        )

        # Updating PG-001 with omitted optional flags MUST preserve created_at and omitted fields
        upd_res = json.loads(
            run_cli(
                "page", "add", "--repo", str(self.repo), "--id", "PG-001",
                "--name", "Ops Dashboard", "--route", "/dashboard", "--update", "--json",
            ).stdout
        )
        self.assertEqual(upd_res["created_at"], p1_res["created_at"])
        self.assertEqual(upd_res["source_files"], ["src/Dashboard.tsx"])
        self.assertEqual(upd_res["frequency"], "high")
        self.assertEqual(upd_res["notes"], "Ops hub")

        # page import --dedupe skips explicit existing ID cleanly (without crashing)
        p_dup = Path(self.tmp.name) / "p_dup.json"
        p_dup.write_text(json.dumps([{"id": "PG-001", "name": "Dup", "route": "/other"}]), encoding="utf-8")
        p_imp = run_cli("page", "import", "--repo", str(self.repo), "--file", str(p_dup), "--dedupe", "--json")
        self.assertEqual(p_imp.returncode, 0, p_imp.stderr)
        self.assertEqual(json.loads(p_imp.stdout)["skipped"], ["PG-001"])

        # Numeric ID sorting: PG-001 < PG-101 < PG-1000
        self.assertEqual(
            run_cli("page", "add", "--repo", str(self.repo), "--id", "PG-1000", "--name", "P1000", "--route", "/p1000").returncode,
            0,
        )
        self.assertEqual(
            run_cli("page", "add", "--repo", str(self.repo), "--id", "PG-101", "--name", "P101", "--route", "/p101").returncode,
            0,
        )
        pages = json.loads(run_cli("page", "list", "--repo", str(self.repo), "--json").stdout)["pages"]
        self.assertEqual([p["id"] for p in pages], ["PG-001", "PG-101", "PG-1000"])

        # Wrapper division inheritance succeeds when item omits `division`
        f_inherit = Path(self.tmp.name) / "findings_D2.json"
        f_inherit.write_text(
            json.dumps(
                {
                    "division": "D2",
                    "issues": [
                        {
                            "page_id": "PG-001",
                            "severity": "P1",
                            "title": "Line one\nLine two paste blocked",
                            "rules": ["UX-039"],
                            "evidence_level": "static-code",
                            "evidence_detail": "Login.tsx:10",
                            "summary": "s",
                            "recommendation": "r",
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )
        imp_ok = run_cli("issue", "import", "--repo", str(self.repo), "--file", str(f_inherit), "--json")
        self.assertEqual(imp_ok.returncode, 0, imp_ok.stderr)
        added_iss = json.loads(run_cli("issue", "list", "--repo", str(self.repo), "--json").stdout)["issues"][0]
        self.assertEqual(added_iss["division"], "D2")
        self.assertEqual(added_iss["title"], "Line one Line two paste blocked")  # normalized single-line

        # Wrapper division conflict rejected
        f_conflict = Path(self.tmp.name) / "findings_conflict.json"
        f_conflict.write_text(
            json.dumps(
                {
                    "division": "D2",
                    "issues": [
                        {
                            "page_id": "PG-001",
                            "division": "D4",
                            "severity": "P2",
                            "title": "Wrong division in D2 file",
                            "rules": ["UX-077"],
                            "evidence_level": "static-code",
                            "evidence_detail": "x:1",
                            "summary": "s",
                            "recommendation": "r",
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )
        self.assertEqual(
            run_cli("issue", "import", "--repo", str(self.repo), "--file", str(f_conflict)).returncode,
            1,
        )

        # Dangling related_issues after --dedupe must be rejected atomically without corrupting state
        f_dangling = Path(self.tmp.name) / "findings_dangling.json"
        f_dangling.write_text(
            json.dumps(
                {
                    "issues": [
                        {
                            "id": "ISS-020",
                            "page_id": "PG-001",
                            "division": "D2",
                            "severity": "P2",
                            "title": "New issue referencing skipped duplicate",
                            "rules": ["UX-039"],
                            "evidence_level": "static-code",
                            "evidence_detail": "x:1",
                            "summary": "s",
                            "recommendation": "r",
                            "related_issues": ["ISS-021"],
                        },
                        {
                            "id": "ISS-021",
                            "page_id": "PG-001",
                            "division": "D2",
                            "severity": "P1",
                            "title": "Line one Line two paste blocked",
                            "rules": ["UX-039"],
                            "evidence_level": "static-code",
                            "evidence_detail": "Login.tsx:10",
                            "summary": "s",
                            "recommendation": "r",
                        },
                    ]
                }
            ),
            encoding="utf-8",
        )
        dang_res = run_cli("issue", "import", "--repo", str(self.repo), "--file", str(f_dangling), "--dedupe", "--json")
        self.assertEqual(dang_res.returncode, 1)
        # Vault must remain clean & valid with only ISS-001
        self.assertEqual(run_cli("validate", "--repo", str(self.repo)).returncode, 0)
        self.assertEqual(json.loads(run_cli("issue", "list", "--repo", str(self.repo), "--json").stdout)["count"], 1)

    def test_strict_filters_canvas_connectivity_and_validator_hardening(self) -> None:
        self.assertEqual(run_cli("init", "--repo", str(self.repo), "--project-name", "FilterCanvas").returncode, 0)
        self.assertEqual(
            run_cli(
                "page", "add", "--repo", str(self.repo), "--name", "Checkout", "--route", "/checkout",
                "--archetypes", "Form/Flow,Mobile",
            ).returncode,
            0,
        )
        self.assertEqual(
            run_cli(
                "issue", "add", "--repo", str(self.repo), "--page", "PG-001", "--division", "D1",
                "--severity", "P0", "--title", "Deferred P0 should be neutral on Canvas",
                "--rules", "UX-009", "--evidence", "static-code", "--evidence-detail", "x:1",
                "--summary", "s", "--recommendation", "r", "--status", "deferred",
            ).returncode,
            0,
        )
        self.assertEqual(
            run_cli(
                "issue", "add", "--repo", str(self.repo), "--page", "PG-001", "--division", "D4",
                "--severity", "P1", "--title", "Active P1 stays orange",
                "--rules", "UX-095", "--evidence", "static-code", "--evidence-detail", "x:2",
                "--summary", "s", "--recommendation", "r",
            ).returncode,
            0,
        )

        # Invalid filters rejected cleanly
        self.assertEqual(run_cli("issue", "list", "--repo", str(self.repo), "--division", "D99").returncode, 1)
        self.assertEqual(run_cli("page", "list", "--repo", str(self.repo), "--archetype", "bogus").returncode, 1)

        # Multi-division filter works
        multi = json.loads(run_cli("issue", "list", "--repo", str(self.repo), "--division", "D1,D4", "--json").stdout)
        self.assertEqual(multi["count"], 2)

        # Canvas: deferred P0 has no alarm color; tracker chain is connected; zero overlaps
        canvas = json.loads((self.repo / ".ui_audit" / "00_Mindmap.canvas").read_text(encoding="utf-8"))
        iss1_node = next(n for n in canvas["nodes"] if n["id"] == "node-iss-ISS-001")
        self.assertNotIn("color", iss1_node)
        edge_pairs = {(e["fromNode"], e["toNode"]) for e in canvas["edges"]}
        self.assertIn(("node-hub", "node-mindmap-md"), edge_pairs)
        self.assertIn(("node-hub", "node-tracker-index"), edge_pairs)
        self.assertIn(("node-tracker-index", "node-tracker-board"), edge_pairs)
        self.assertIn(("node-tracker-board", "node-tracker-log"), edge_pairs)
        self.assertEqual(run_cli("validate", "--repo", str(self.repo)).returncode, 0)

        # Validator catches corrupted division-rule ownership directly in audit_state.json
        st_path = self.repo / ".ui_audit" / ".state" / "audit_state.json"
        st = json.loads(st_path.read_text(encoding="utf-8"))
        st["issues"][0]["division"] = "D4"  # UX-009 is owned by D1
        st_path.write_text(json.dumps(st, indent=2), encoding="utf-8")
        val_bad = run_cli("validate", "--repo", str(self.repo), "--json")
        self.assertEqual(val_bad.returncode, 1)
        self.assertTrue(
            any("does not own any cited rule" in e for e in json.loads(val_bad.stdout)["errors"]),
            val_bad.stdout,
        )


V1_STATE = {
    "schema_version": "1.0.0",
    "project": {"name": "Example App", "stack": "React + TypeScript + Vite", "working_language": "en",
                "created_at": "2026-11-24T12:00:00Z", "updated_at": "2026-11-24T12:00:00Z"},
    "counters": {"page": 1, "issue": 1},
    "pages": [{"id": "PG-001", "slug": "login", "name": "Login", "route": "/login",
               "archetypes": ["Auth", "Form/Flow"], "frequency": "medium", "environment": "both",
               "source_files": ["src/pages/LoginPage.tsx"], "states": ["default", "loading", "error"],
               "evidence_level": "static-code", "notes": "Email + password login screen",
               "created_at": "2026-11-24T12:00:00Z", "updated_at": "2026-11-24T12:00:00Z"}],
    "issues": [{"id": "ISS-001", "slug": "password-paste-blocked-on-login", "part": "part1-product",
                "division": "D2", "page_id": "PG-001", "severity": "P1", "status": "open",
                "title": "Password field blocks clipboard paste", "rules": ["UX-039"],
                "evidence_level": "static-code",
                "evidence_detail": "src/pages/LoginPage.tsx:42 prevents default on paste event",
                "source_files": ["src/pages/LoginPage.tsx"],
                "summary": "Users relying on password managers cannot paste credentials.",
                "recommendation": "Remove the paste handler and add the autofill hint.",
                "related_issues": [], "verification_evidence": "", "verification_level": "",
                "commit_sha": "", "files_changed": [],
                "history": [{"at": "2026-11-24T12:00:00Z", "event": "created", "status": "open",
                             "note": "Initial audit finding"}],
                "created_at": "2026-11-24T12:00:00Z", "updated_at": "2026-11-24T12:00:00Z"}],
}


class TestVaultDocumentsEvidenceAndProjectRules(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "sample-app"
        self.repo.mkdir()
        self.vault = self.repo / ".ui_audit"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def cli(self, *args: str, ok: bool = True) -> dict:
        proc = run_cli(*args, "--repo", str(self.repo), "--json")
        if ok:
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        else:
            self.assertNotEqual(proc.returncode, 0, proc.stdout)
        return json.loads(proc.stdout)

    def add_page(self) -> None:
        self.cli("page", "add", "--name", "Login", "--route", "/login", "--archetypes", "Auth,Form/Flow")

    def write_findings(self, payload: dict) -> Path:
        path = self.vault / ".cache" / "findings.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

    def test_authored_documents_are_scaffolded_once_and_never_rewritten(self) -> None:
        self.cli("init", "--project-name", "Sample App")
        for rel in ("PROJECT.md", "05_Design/DESIGN.md", "05_Design/COMPONENTS.md"):
            text = (self.vault / rel).read_text(encoding="utf-8")
            self.assertIn("Sample App", text)
            self.assertNotIn("generated_by: ux-vault", text)
            self.assertNotIn("{{", text)
        self.assertTrue((self.vault / "05_Design" / "screens").is_dir())
        self.assertTrue((self.vault / "06_Evidence").is_dir())
        self.assertIn("[[PROJECT|", (self.vault / "00_Home.md").read_text(encoding="utf-8"))

        edited = "# Design contract\n\nOur own words, linking [[05_Design/COMPONENTS|the catalog]].\n"
        (self.vault / "05_Design" / "DESIGN.md").write_text(edited, encoding="utf-8")
        contract = self.vault / "05_Design" / "screens" / "login.md"
        contract.write_text("# Login — `/login`\n\nJob: sign in.\n", encoding="utf-8")

        self.cli("sync")
        self.assertTrue(self.cli("validate")["ok"])
        self.cli("init", "--force", "--project-name", "Sample App")
        self.assertEqual((self.vault / "05_Design" / "DESIGN.md").read_text(encoding="utf-8"), edited)
        self.assertTrue(contract.is_file())

        (self.vault / "PROJECT.md").unlink()
        self.assertFalse(self.cli("validate", ok=False)["ok"])
        self.cli("sync")
        self.assertTrue(self.cli("validate")["ok"])

    def test_vault_written_by_1_0_0_still_loads_syncs_and_validates(self) -> None:
        (self.vault / ".state").mkdir(parents=True)
        (self.vault / ".state" / "audit_state.json").write_text(json.dumps(V1_STATE), encoding="utf-8")
        self.cli("sync")
        report = self.cli("validate")
        self.assertTrue(report["ok"], report)
        self.assertEqual(self.cli("status")["coverage_gaps"], [f"PG-001/D{n}" for n in range(1, 6)])
        self.cli("issue", "update", "--id", "ISS-001", "--status", "in_progress")
        self.assertTrue((self.vault / "PROJECT.md").is_file())

    def test_screenshots_must_exist_and_are_embedded(self) -> None:
        self.cli("init")
        self.add_page()
        finding = {
            "page_id": "PG-001", "severity": "P1", "title": "Password field blocks paste", "rules": ["UX-039"],
            "evidence_level": "live-verified", "evidence_detail": "Paste does nothing at 390x844",
            "summary": "Password managers cannot fill the field.", "recommendation": "Remove the paste handler.",
            "screenshots": ["06_Evidence/PG-001_paste.png"],
        }
        missing = self.cli("issue", "import", "--file", str(self.write_findings({"division": "D2", "issues": [finding]})), ok=False)
        self.assertIn("not found", missing["error"])
        (self.vault / "06_Evidence" / "PG-001_paste.png").write_bytes(b"\x89PNG\r\n")
        self.cli("issue", "import", "--file", str(self.write_findings({"division": "D2", "issues": [finding]})))
        note = next((self.vault / "02_Issues").glob("ISS-001_*.md")).read_text(encoding="utf-8")
        self.assertIn("![[06_Evidence/PG-001_paste.png]]", note)
        self.assertTrue(self.cli("validate")["ok"])

        outside = dict(finding, title="Other", screenshots=["../secrets.png"])
        self.cli("issue", "import", "--file", str(self.write_findings({"division": "D2", "issues": [outside]})), ok=False)
        (self.vault / "06_Evidence" / "after.png").write_bytes(b"\x89PNG\r\n")
        updated = self.cli("issue", "update", "--id", "ISS-001", "--screenshots-add", ".ui_audit/06_Evidence/after.png")
        self.assertEqual(updated["screenshots"], ["06_Evidence/PG-001_paste.png", "06_Evidence/after.png"])

    def test_coverage_distinguishes_clean_from_unexamined(self) -> None:
        self.cli("init")
        self.add_page()
        self.assertEqual(len(self.cli("status")["coverage_gaps"]), 5)
        record = {"page_id": "PG-001", "evidence_level": "visual-only", "checked": "default at 375 and 1440",
                  "not_assessed": ["UX-096"], "note": "No device available"}
        result = self.cli("issue", "import", "--file", str(self.write_findings({"division": "D4", "coverage": [record]})))
        self.assertEqual((result["added"], result["coverage_recorded"]), ([], 1))
        self.assertEqual(self.cli("status")["coverage_gaps"], ["PG-001/D1", "PG-001/D2", "PG-001/D3", "PG-001/D5"])
        coverage_note = (self.vault / "03_Tracker" / "Coverage.md").read_text(encoding="utf-8")
        self.assertIn("`UX-096`", coverage_note)
        self.assertIn("No device available", coverage_note)

        record["evidence_level"] = "live-verified"
        self.cli("issue", "import", "--file", str(self.write_findings({"division": "D4", "coverage": [record]})))
        state = json.loads((self.vault / ".state" / "audit_state.json").read_text(encoding="utf-8"))
        self.assertEqual([c["evidence_level"] for c in state["coverage"]], ["live-verified"])
        bad = dict(record, not_assessed=["UX-999"])
        self.cli("issue", "import", "--file", str(self.write_findings({"division": "D4", "coverage": [bad]})), ok=False)
        self.assertTrue(self.cli("validate")["ok"])

    def test_project_rules_can_be_registered_and_cited(self) -> None:
        self.cli("init")
        self.add_page()
        self.cli("rules", "add", "--id", "PRJ-001", "--division", "D4", "--title", "Prices show VAT status",
                 "--statement", "Every price states whether VAT is included.",
                 "--why", "B2B and B2C customers read the same pages.")
        self.cli("rules", "add", "--id", "PRJ-001", "--division", "D4", "--title", "x", "--statement", "x", "--why", "x", ok=False)
        self.cli("rules", "add", "--id", "UX-200", "--division", "D4", "--title", "x", "--statement", "x", "--why", "x", ok=False)
        shown = self.cli("rules", "show", "PRJ-001")["rule"]
        self.assertEqual(shown["source"], "PROJECT.md")
        self.assertEqual(json.loads(run_cli("rules", "list", "--json").stdout)["count"], 116)
        self.assertEqual(self.cli("rules", "list")["count"], 117)
        added = self.cli("issue", "add", "--page", "PG-001", "--division", "D4", "--severity", "P2",
                         "--title", "Plan price omits VAT status", "--rules", "PRJ-001", "--evidence", "static-code",
                         "--evidence-detail", "src/Pricing.tsx:12", "--summary", "Buyers cannot tell the final price.",
                         "--recommendation", "State VAT status beside the price.")
        self.assertEqual(added["part"], "part1-product")
        self.assertIn("PRJ-001", (self.vault / "04_Rules_And_Divisions" / "D4_Visual_Microcopy_Mobile.md").read_text(encoding="utf-8"))
        self.assertTrue(self.cli("validate")["ok"])


class TestPackaging(unittest.TestCase):
    def test_skill_names_match_directories_and_descriptions_exist(self) -> None:
        skills = sorted((PLUGIN_ROOT / "skills").glob("*/SKILL.md"))
        self.assertEqual([s.parent.name for s in skills], ["ux-audit", "ux-core", "ux-design", "ux-fix"])
        for skill in skills:
            front = skill.read_text(encoding="utf-8").split("---")[1]
            self.assertIn(f"name: {skill.parent.name}\n", front)
            self.assertRegex(front, r"description: \S.{60,}")

    def test_every_relative_markdown_link_resolves(self) -> None:
        link_re = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
        for md in PLUGIN_ROOT.rglob("*.md"):
            for target in link_re.findall(md.read_text(encoding="utf-8")):
                if re.match(r"[a-z]+:", target):
                    continue
                self.assertTrue((md.parent / target).exists(), f"{md.relative_to(PLUGIN_ROOT)} links to missing {target}")

    def test_skills_carry_no_host_specific_paths(self) -> None:
        for path in list((PLUGIN_ROOT / "skills").rglob("*.md")) + list((PLUGIN_ROOT / "skills").rglob("*.py")):
            text = path.read_text(encoding="utf-8")
            for needle in ("~/.gemini", "~/.claude", "~/.codex", ".gemini/config"):
                self.assertNotIn(needle, text, f"{path.relative_to(PLUGIN_ROOT)} hardcodes {needle}")

    def test_manifest_versions_agree(self) -> None:
        versions = {
            name: json.loads((PLUGIN_ROOT / name).read_text(encoding="utf-8"))["version"]
            for name in ("plugin.json", "gemini-extension.json", ".claude-plugin/plugin.json",
                         ".codex-plugin/plugin.json", ".muse-plugin/plugin.json")
        }
        self.assertEqual(len(set(versions.values())), 1, versions)
        self.assertIn(f"## {versions['plugin.json']}", (PLUGIN_ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
