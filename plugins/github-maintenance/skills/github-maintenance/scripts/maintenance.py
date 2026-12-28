#!/usr/bin/env python3
"""GitHub Actions audit, frozen cleanup plans and verified serial execution."""
import argparse
import contextlib
import datetime as dt
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import quote

UTC = dt.timezone.utc
PROTECT = r"manifest|secret|credential|signing|certificate"


class ApiError(RuntimeError):
    pass


def timestamp(value):
    return dt.datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC)


def now():
    return dt.datetime.now(UTC)


def iso(value):
    return value.isoformat().replace("+00:00", "Z")


def api(endpoint, method="GET", missing=False):
    # gh handles existing authentication. No token enters command arguments/logs.
    result = subprocess.run(
        ["gh", "api", "--method", method, "--include", endpoint],
        capture_output=True, text=True,
    )
    match = re.search(r"^HTTP/\S+\s+(\d+)", result.stdout, re.M)
    status = int(match.group(1)) if match else None
    if missing and status == 404:
        return 404, None
    expected = 204 if method == "DELETE" else 200
    if result.returncode or status != expected:
        raise ApiError(f"{method} {endpoint}: HTTP {status or 'unknown'}; no retry")
    body = re.split(r"\r?\n\r?\n", result.stdout, maxsplit=1)
    return status, json.loads(body[1]) if expected == 200 else None


def collection(endpoint, field=None):
    result = subprocess.run(
        ["gh", "api", "--method", "GET", "--paginate", "--slurp", endpoint],
        capture_output=True, text=True,
    )
    if result.returncode:
        raise ApiError(f"GET {endpoint}: collection unavailable; no retry")
    pages = json.loads(result.stdout)
    items = []
    for page in pages:
        rows = page[field] if field else page
        if not isinstance(rows, list):
            raise ApiError(f"GET {endpoint}: unexpected collection")
        items.extend(rows)
    return items


def totals(items):
    return {"count": len(items), "bytes": sum(i["size_in_bytes"] for i in items)}


def scope(org, repo):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*", org):
        raise ValueError("Invalid organization name")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", repo) or repo in (".", ".."):
        raise ValueError("Invalid repository name")
    return f"repos/{quote(org, safe='')}/{quote(repo, safe='')}"


def inventory(org, repo):
    base = scope(org, repo)
    _, identity = api(base)
    artifacts = collection(base + "/actions/artifacts?per_page=100", "artifacts")
    caches = collection(base + "/actions/caches?per_page=100", "actions_caches")
    return {"name": repo, "id": identity["id"], "artifacts": artifacts, "caches": caches}


def select_artifacts(items, cutoff, keep_runs=3, pattern=PROTECT, protect_ids=()):
    protected = set(protect_ids)
    groups = {}
    for item in items:
        if re.search(pattern, item["name"], re.I):
            protected.add(item["id"])
        group = "__dockerbuild__" if item["name"].endswith(".dockerbuild") else item["name"]
        groups.setdefault(group, []).append(item)
    for rows in groups.values():
        recent_runs = []
        for item in sorted(rows, key=lambda x: timestamp(x["created_at"]), reverse=True):
            producer = item.get("workflow_run", {}).get("id")
            # Missing producer identity must not collapse unknown runs into one.
            key = producer if producer is not None else ("unknown", item["id"])
            if key not in recent_runs:
                recent_runs.append(key)
        retained = set(recent_runs[:keep_runs])
        for item in rows:
            producer = item.get("workflow_run", {}).get("id")
            key = producer if producer is not None else ("unknown", item["id"])
            if key in retained:
                protected.add(item["id"])
    candidates = [i for i in items if timestamp(i["created_at"]) < cutoff and i["id"] not in protected]
    return candidates, [i for i in items if i["id"] in protected]


def identity(item, resource):
    fields = ("id", "name", "size_in_bytes", "created_at") if resource == "artifact" else (
        "id", "key", "ref", "size_in_bytes", "created_at"
    )
    value = {key: item[key] for key in fields}
    if resource == "artifact":
        value["workflow_run_id"] = item.get("workflow_run", {}).get("id")
    else:
        value["version"] = item.get("version")
        value["last_accessed_at"] = item["last_accessed_at"]
    return value


def save_new(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2, ensure_ascii=False)
        stream.write("\n")


def checkpoint(path, data):
    path = Path(path)
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".journal-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(data, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


@contextlib.contextmanager
def locks(org, repos, directory):
    handles = []
    root = Path(directory)
    root.mkdir(parents=True, exist_ok=True)
    try:
        for repo in sorted(repos):
            scope(org, repo)
            handle = (root / f"{org.lower()}-{repo.lower()}.lock").open("a")
            handles.append(handle)
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise RuntimeError(f"Another executor holds the lock for {org}/{repo}")
        yield
    finally:
        for handle in handles:
            handle.close()


def build_plan(org, repositories, days=10, keep_runs=3, pattern=PROTECT, protect_ids=()):
    if days < 1 or keep_runs < 0:
        raise ValueError("days must be positive; keep-runs must be nonnegative")
    re.compile(pattern)
    created = now()
    cutoff = created - dt.timedelta(days=days)
    result = {"schema": 1, "org": org, "created_at": iso(created), "cutoff": iso(cutoff),
              "days": days, "keep_runs": keep_runs, "protect_pattern": pattern,
              "protect_ids": list(protect_ids), "repositories": []}
    for repo in repositories:
        inv = inventory(org, repo)
        candidates, protected = select_artifacts(inv["artifacts"], cutoff, keep_runs, pattern, protect_ids)
        stale = [i for i in inv["caches"] if timestamp(i["last_accessed_at"]) < cutoff]
        result["repositories"].append({
            "name": repo, "id": inv["id"],
            "before": {"artifacts": totals(inv["artifacts"]), "caches": totals(inv["caches"])},
            "protected": [identity(i, "artifact") for i in protected],
            "artifacts": [identity(i, "artifact") for i in candidates],
            "caches": [identity(i, "cache") for i in stale],
        })
    return result


def validate_plan(plan):
    if plan["schema"] != 1 or not plan["repositories"]:
        raise ValueError("Unsupported or empty plan")
    created = timestamp(plan["created_at"])
    age = now() - created
    if age < dt.timedelta(0) or age > dt.timedelta(hours=24):
        raise ValueError("Plan is future-dated or older than 24 hours; generate a fresh plan")
    cutoff = timestamp(plan["cutoff"])
    if plan["days"] < 1 or cutoff != created - dt.timedelta(days=plan["days"]):
        raise ValueError("Plan cutoff does not match its age rule")
    if plan["keep_runs"] < 0:
        raise ValueError("Invalid keep-runs")
    seen = set()
    for repo in plan["repositories"]:
        scope(plan["org"], repo["name"])
        if repo["name"].lower() in seen:
            raise ValueError("Duplicate repository in plan")
        seen.add(repo["name"].lower())
        for resource in ("artifacts", "caches"):
            ids = [i["id"] for i in repo[resource]]
            if len(ids) != len(set(ids)):
                raise ValueError("Duplicate resource IDs")
            for item in repo[resource]:
                age_field = "created_at" if resource == "artifacts" else "last_accessed_at"
                if timestamp(item[age_field]) >= cutoff:
                    raise ValueError("Plan contains an ineligible resource")
    return cutoff


def execute(plan, output, lock_dir):
    cutoff = validate_plan(plan)
    journal = {"schema": 1, "org": plan["org"], "cutoff": plan["cutoff"],
               "started_at": iso(now()), "status": "running", "items": [], "after": []}
    with locks(plan["org"], [r["name"] for r in plan["repositories"]], lock_dir):
        save_new(output, journal)
        try:
            for repo in plan["repositories"]:
                base = scope(plan["org"], repo["name"])
                fresh = inventory(plan["org"], repo["name"])
                if fresh["id"] != repo["id"]:
                    raise ValueError("Repository identity changed")
                eligible, _ = select_artifacts(fresh["artifacts"], cutoff, plan["keep_runs"],
                                               plan["protect_pattern"], plan["protect_ids"])
                eligible_ids = {i["id"] for i in eligible}
                for resource, endpoint in (("artifacts", "artifacts"), ("caches", "caches")):
                    kind = "artifact" if resource == "artifacts" else "cache"
                    for item in repo[resource]:
                        record = {"repo": repo["name"], "resource": kind, "id": item["id"],
                                  "bytes": item["size_in_bytes"], "status": "checking"}
                        journal["items"].append(record)
                        checkpoint(output, journal)
                        path = base + f"/actions/{endpoint}/{item['id']}"
                        if kind == "artifact":
                            status, current = api(path, missing=True)
                        else:
                            # GitHub has no GET /actions/caches/{id}; use the paginated list.
                            current = next((c for c in collection(base + "/actions/caches?per_page=100",
                                                                  "actions_caches") if c["id"] == item["id"]), None)
                        if current is None:
                            record["status"] = "already-absent"
                            checkpoint(output, journal)
                            continue
                        current_id = identity(current, kind)
                        expected = dict(item)
                        if kind == "cache":
                            current_id.pop("last_accessed_at")
                            expected.pop("last_accessed_at")
                        if current_id != expected:
                            raise ValueError(f"Identity changed: {repo['name']}/{kind}/{item['id']}")
                        if kind == "artifact":
                            if item["id"] not in eligible_ids:
                                record["status"] = "protected-now"
                                checkpoint(output, journal)
                                continue
                            run_id = item["workflow_run_id"]
                            if run_id is None:
                                raise ValueError("Missing producer run; cannot verify completion")
                            _, run = api(base + f"/actions/runs/{run_id}")
                            if run["status"] != "completed":
                                raise ValueError(f"Producer run {run_id} is not completed")
                        elif timestamp(current["last_accessed_at"]) >= cutoff:
                            record["status"] = "recently-used"
                            checkpoint(output, journal)
                            continue
                        record["status"] = "deleting"
                        checkpoint(output, journal)
                        api(path, method="DELETE")
                        if kind == "artifact":
                            status, _ = api(path, missing=True)
                            absent = status == 404
                        else:
                            absent = not any(c["id"] == item["id"] for c in collection(
                                base + "/actions/caches?per_page=100", "actions_caches"))
                        if not absent:
                            record["status"] = "verification-failed"
                            raise ApiError(f"Delete not verified for {path}")
                        record["status"] = "deleted"
                        checkpoint(output, journal)
                final = inventory(plan["org"], repo["name"])
                remaining, protected = select_artifacts(final["artifacts"], cutoff, plan["keep_runs"],
                                                        plan["protect_pattern"], plan["protect_ids"])
                journal["after"].append({"repo": repo["name"], "artifacts": totals(final["artifacts"]),
                    "caches": totals(final["caches"]), "remaining_eligible_artifacts": [i["id"] for i in remaining],
                    "remaining_eligible_caches": [i["id"] for i in final["caches"]
                                                  if timestamp(i["last_accessed_at"]) < cutoff],
                    "protected_artifacts": totals(protected)})
            journal["status"] = "partial" if any(
                r["remaining_eligible_artifacts"] or r["remaining_eligible_caches"]
                for r in journal["after"]) else "completed"
        except Exception as exc:
            journal["status"] = "partial"
            journal["error"] = str(exc)
            raise
        finally:
            journal["finished_at"] = iso(now())
            deleted = [i for i in journal["items"] if i["status"] == "deleted"]
            journal["verified_deleted"] = {"count": len(deleted), "bytes": sum(i["bytes"] for i in deleted)}
            checkpoint(output, journal)
    return journal


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    for mode in ("audit", "plan"):
        p = sub.add_parser(mode)
        p.add_argument("--org", required=True)
        p.add_argument("--repo", action="append", default=[])
        p.add_argument("--output", required=True)
        if mode == "plan":
            p.add_argument("--days", type=int, default=10)
            p.add_argument("--keep-runs", type=int, default=3)
            p.add_argument("--protect-pattern", default=PROTECT)
            p.add_argument("--protect-id", action="append", type=int, default=[])
    p = sub.add_parser("apply")
    p.add_argument("--plan", required=True)
    p.add_argument("--authorized", action="store_true")
    p.add_argument("--output", required=True)
    p.add_argument("--lock-dir", default=str(Path(tempfile.gettempdir()) / f"mbbe-github-maintenance-{os.getuid()}"))
    args = parser.parse_args()
    try:
        if args.mode == "apply":
            if not args.authorized:
                raise ValueError("apply requires existing user authorization and --authorized")
            plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
            execute(plan, args.output, args.lock_dir)
        elif args.mode == "plan":
            if not args.repo:
                raise ValueError("Cleanup plans require explicit --repo values")
            save_new(args.output, build_plan(args.org, args.repo, args.days, args.keep_runs,
                                             args.protect_pattern, args.protect_id))
        else:
            repos = args.repo or [r["name"] for r in collection(f"orgs/{quote(args.org)}/repos?per_page=100&type=all")]
            data = {"org": args.org, "at": iso(now()), "repositories": [], "errors": []}
            current = now()
            for kind in ("usage/summary", "usage"):
                try:
                    _, data[kind] = api(f"organizations/{quote(args.org)}/settings/billing/{kind}?year={current.year}&month={current.month}")
                except ApiError as exc:
                    data["errors"].append(str(exc))
            for repo in repos:
                try:
                    inv = inventory(args.org, repo)
                except ApiError as exc:
                    data["errors"].append(str(exc))
                    data["status"] = "partial"
                    save_new(args.output, data)
                    raise
                data["repositories"].append({"name": repo, "id": inv["id"],
                    "artifacts": totals(inv["artifacts"]),
                    "expired_artifacts": totals([i for i in inv["artifacts"] if i["expired"]]),
                    "active_artifacts": totals([i for i in inv["artifacts"] if not i["expired"]]),
                    "caches": totals(inv["caches"])})
            save_new(args.output, data)
        print(f"Saved {args.mode} evidence to {args.output}")
    except (ApiError, ValueError, OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
        parser.exit(1, f"Stopped: {exc}\n")


if __name__ == "__main__":
    main()
