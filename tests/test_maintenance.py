import datetime as dt
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("maintenance", ROOT / "plugins/github-maintenance/skills/github-maintenance/scripts/maintenance.py")
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)
CURRENT = dt.datetime(2026, 10, 4, 12, tzinfo=m.UTC)


def artifact(number, name="build", days=20):
    return {"id": number, "name": name, "size_in_bytes": 100,
            "created_at": m.iso(CURRENT - dt.timedelta(days=days)),
            "expired": False, "workflow_run": {"id": number + 100}}


def cache(days=20):
    return {"id": 99, "key": "dependencies", "ref": "refs/heads/main", "version": "v1",
            "created_at": m.iso(CURRENT - dt.timedelta(days=30)),
            "last_accessed_at": m.iso(CURRENT - dt.timedelta(days=days)), "size_in_bytes": 200}


class MaintenanceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.now_patch = patch.object(m, "now", return_value=CURRENT)
        self.now_patch.start()
        self.addCleanup(self.now_patch.stop)

    def plan(self, artifacts=(), caches=()):
        inv = {"name": "example", "id": 123, "artifacts": list(artifacts), "caches": list(caches)}
        with patch.object(m, "inventory", return_value=inv):
            return m.build_plan("MBBe-Software", ["example"], keep_runs=0), inv

    def execute(self, plan):
        return m.execute(plan, Path(self.temp.name) / "journal.json", Path(self.temp.name) / "locks")

    def test_retains_three_runs_and_sensitive_and_live_ids(self):
        rows = [artifact(i, days=30-i) for i in range(1, 6)]
        rows += [artifact(6, "release-signing"), artifact(7, "old-live")]
        candidates, protected = m.select_artifacts(rows, CURRENT-dt.timedelta(days=10), protect_ids=[7])
        self.assertEqual([i["id"] for i in candidates], [1, 2])
        self.assertEqual({i["id"] for i in protected}, {3, 4, 5, 6, 7})

    def test_unique_dockerbuild_names_share_retention_group(self):
        rows = [artifact(i, f"unique-{i}.dockerbuild", 30-i) for i in range(1, 6)]
        candidates, _ = m.select_artifacts(rows, CURRENT-dt.timedelta(days=10))
        self.assertEqual([i["id"] for i in candidates], [1, 2])

    def test_stale_cache_uses_access_not_creation(self):
        plan, _ = self.plan(caches=[cache(days=1)])
        self.assertEqual(plan["repositories"][0]["caches"], [])

    def test_plan_expiry_and_cutoff_tampering(self):
        plan, _ = self.plan()
        plan["created_at"] = m.iso(CURRENT-dt.timedelta(hours=25))
        with self.assertRaises(ValueError):
            m.validate_plan(plan)
        plan, _ = self.plan()
        plan["days"] = 1
        with self.assertRaises(ValueError):
            m.validate_plan(plan)

    def test_artifact_delete_requires_completed_run_and_verification(self):
        a = artifact(1)
        plan, inv = self.plan([a])
        empty = {**inv, "artifacts": []}
        def api(path, method="GET", missing=False):
            if path.endswith("/runs/101"):
                return 200, {"status": "completed"}
            if method == "DELETE":
                return 204, None
            return (200, a) if api.calls == 0 else (404, None)
        api.calls = 0
        def wrapped(path, method="GET", missing=False):
            result = api(path, method, missing)
            if method == "DELETE":
                api.calls += 1
            return result
        with patch.object(m, "inventory", side_effect=[inv, empty]), patch.object(m, "api", side_effect=wrapped):
            journal = self.execute(plan)
        self.assertEqual(journal["status"], "completed")
        self.assertEqual(journal["verified_deleted"], {"count": 1, "bytes": 100})

    def test_active_producer_stops_without_delete(self):
        a = artifact(1)
        plan, inv = self.plan([a])
        with patch.object(m, "inventory", return_value=inv), patch.object(m, "api", side_effect=[(200, a), (200, {"status": "in_progress"})]) as api:
            with self.assertRaises(ValueError):
                self.execute(plan)
        self.assertTrue(all(c.kwargs.get("method", "GET") != "DELETE" for c in api.call_args_list))
        journal = json.loads((Path(self.temp.name)/"journal.json").read_text())
        self.assertEqual(journal["status"], "partial")
        self.assertEqual(journal["verified_deleted"]["count"], 0)

    def test_cache_uses_list_before_and_after_no_get_by_id(self):
        c = cache()
        plan, inv = self.plan(caches=[c])
        with patch.object(m, "inventory", side_effect=[inv, {**inv, "caches": []}]), patch.object(m, "collection", side_effect=[[c], []]), patch.object(m, "api", return_value=(204, None)) as api:
            journal = self.execute(plan)
        api.assert_called_once_with("repos/MBBe-Software/example/actions/caches/99", method="DELETE")
        self.assertEqual(journal["verified_deleted"]["bytes"], 200)

    def test_recent_cache_is_skipped(self):
        plan, inv = self.plan(caches=[cache()])
        recent = cache(days=1)
        with patch.object(m, "inventory", side_effect=[inv, {**inv, "caches": [recent]}]), patch.object(m, "collection", return_value=[recent]), patch.object(m, "api") as api:
            journal = self.execute(plan)
        api.assert_not_called()
        self.assertEqual(journal["items"][0]["status"], "recently-used")
        self.assertEqual(journal["verified_deleted"]["count"], 0)

    def test_failed_verification_is_not_counted_as_deleted(self):
        c = cache()
        plan, inv = self.plan(caches=[c])
        with patch.object(m, "inventory", return_value=inv), patch.object(m, "collection", return_value=[c]), patch.object(m, "api", return_value=(204, None)):
            with self.assertRaises(m.ApiError):
                self.execute(plan)
        journal = json.loads((Path(self.temp.name)/"journal.json").read_text())
        self.assertEqual(journal["verified_deleted"]["count"], 0)
        self.assertEqual(journal["items"][0]["status"], "verification-failed")

    def test_ambiguous_delete_stops_without_retry(self):
        c = cache()
        plan, inv = self.plan(caches=[c])
        with patch.object(m, "inventory", return_value=inv), patch.object(m, "collection", return_value=[c]), patch.object(m, "api", side_effect=m.ApiError("DELETE outcome unknown")) as api:
            with self.assertRaises(m.ApiError):
                self.execute(plan)
        self.assertEqual(api.call_count, 1)
        journal = json.loads((Path(self.temp.name)/"journal.json").read_text())
        self.assertEqual(journal["items"][0]["status"], "deleting")
        self.assertEqual(journal["verified_deleted"]["count"], 0)

    def test_apply_requires_authorized_flag_before_reading_plan(self):
        import sys
        with patch.object(sys, "argv", ["maintenance.py", "apply", "--plan", "/nonexistent", "--output", "/nonexistent"]), patch.object(m, "execute") as execute:
            with self.assertRaises(SystemExit) as result:
                m.main()
        self.assertEqual(result.exception.code, 1)
        execute.assert_not_called()

    def test_repository_identity_changed_stops(self):
        plan, inv = self.plan([artifact(1)])
        with patch.object(m, "inventory", return_value={**inv, "id": 456}), patch.object(m, "api") as api:
            with self.assertRaises(ValueError):
                self.execute(plan)
        api.assert_not_called()

    def test_lock_blocks_second_executor(self):
        directory = Path(self.temp.name)/"locks"
        with m.locks("MBBe-Software", ["example"], directory):
            with self.assertRaises(RuntimeError):
                with m.locks("mbbe-software", ["EXAMPLE"], directory):
                    pass

    def test_journal_cannot_be_overwritten(self):
        plan, _ = self.plan()
        m.save_new(Path(self.temp.name)/"journal.json", {"preserve": True})
        with self.assertRaises(FileExistsError), patch.object(m, "inventory") as inv:
            self.execute(plan)
        inv.assert_not_called()

    def test_collection_paginates_and_failure_is_not_zero(self):
        result = subprocess.CompletedProcess([], 0, '[{"artifacts":[{"id":1}]},{"artifacts":[{"id":2}]}]', '')
        with patch.object(m.subprocess, "run", return_value=result) as run:
            self.assertEqual(m.collection("example", "artifacts"), [{"id": 1}, {"id": 2}])
        self.assertIn("--paginate", run.call_args.args[0])
        result.returncode = 1
        with patch.object(m.subprocess, "run", return_value=result), self.assertRaises(m.ApiError):
            m.collection("example", "artifacts")

    def test_auth_failure_is_not_missing(self):
        result = subprocess.CompletedProcess([], 1, "HTTP/2.0 403 Forbidden\n\n{}", "")
        with patch.object(m.subprocess, "run", return_value=result), self.assertRaises(m.ApiError):
            m.api("example", missing=True)

    def test_scope_rejects_path_traversal(self):
        with self.assertRaises(ValueError):
            m.scope("MBBe-Software", "../other")


if __name__ == "__main__":
    unittest.main()
