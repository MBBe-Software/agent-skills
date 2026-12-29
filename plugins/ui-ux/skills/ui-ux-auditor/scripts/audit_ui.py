"""Check the evidence in a UI/UX audit and render its reports. Reads GitHub only with --sync; never writes to it."""
import argparse
import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

AUDITS = "ui-ux-audits"
DEFAULTS = {
    "severities": ["blocker", "major", "minor"],
    "areas": [],
    "issues": {"repo": None, "severity_prefix": "ui:", "area_prefix": "area:",
               "verified_label": "audit:verified", "expansion_label": "scope-expansion"},
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_config(root):
    """Merge the project's config.json over the defaults. Unknown keys are errors, so typos surface."""
    path = root / AUDITS / "config.json"
    given = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    require(isinstance(given, dict) and isinstance(given.get("issues", {}), dict), "Invalid config.json")
    unknown = (given.keys() - DEFAULTS.keys()) | (given.get("issues", {}).keys() - DEFAULTS["issues"].keys())
    require(not unknown, f"Unknown config keys: {', '.join(sorted(unknown))}")
    config = {**DEFAULTS, **given, "issues": {**DEFAULTS["issues"], **given.get("issues", {})}}
    for key in ("severities", "areas"):
        require(isinstance(config[key], list) and all(isinstance(v, str) and v for v in config[key]),
                f"Expected a list of names for {key}")
    require(config["severities"], "Config needs at least one severity")
    repo = config["issues"]["repo"]
    require(repo is None or isinstance(repo, str) and re.fullmatch(r"[\w.-]+/[\w.-]+", repo),
            "issues.repo must be owner/name or null")
    return config


def setup(root):
    """Create the project profile and config, leaving existing files alone."""
    base = root / AUDITS
    base.mkdir(exist_ok=True)
    template = Path(__file__).resolve().parents[1] / "assets/PROJECT.md"
    for path, text in ((base / "PROJECT.md", template.read_text(encoding="utf-8")),
                       (base / "config.json", json.dumps(DEFAULTS, indent=2) + "\n")):
        if path.exists():
            print(f"kept {path}")
        else:
            path.write_text(text, encoding="utf-8")
            print(f"created {path}")


def line(value):
    require(isinstance(value, str) and value.strip() and len(value.splitlines()) == 1,
            "Expected nonempty single-line text")
    return value.strip()


def is_media(header):
    """Recognise common image and video files by signature, whatever their extension."""
    return (header.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff", b"GIF87a", b"GIF89a", b"\x1aE\xdf\xa3"))
            or header[:4] == b"RIFF" and header[8:12] == b"WEBP"
            or header[4:8] == b"ftyp")


def evidence(root, ref, capture=False):
    """True if a capture is a readable image or video, or a source file (and its line, if given) exists."""
    path, number = line(ref), None
    if not capture and (match := re.fullmatch(r"(.+):(\d+)", path)):
        path, number = match[1], int(match[2])
    base = root / "captures" if capture else root
    file = (base / path).resolve()
    require(not Path(path).is_absolute() and file.is_relative_to(base.resolve()),
            f"Invalid evidence path: {ref}")
    if not file.is_file():
        return False
    with file.open("rb") as stream:
        if capture:
            header = stream.read(24)
            return len(header) == 24 and is_media(header)
        return number is None or any(i == number for i, _ in enumerate(stream, 1))


def examine(targets, reviews, root, out):
    """A target is covered by any one kind of evidence, as long as nothing it cites is missing."""
    require(isinstance(reviews, dict) and reviews.keys() <= targets.keys(),
            "Review target outside frozen scope")
    rows = []
    missing_evidence = {}
    for key, description in targets.items():
        item = reviews.get(key, {})
        unknown = item.keys() - {"code", "captures", "observations"}
        require(not unknown, f"Unknown review fields: {', '.join(sorted(unknown))}")
        rows.append(f"## {line(key)} — {line(description)}")
        missing = []
        for field in ("code", "captures", "observations"):
            refs = item.get(field, [])
            require(isinstance(refs, list), f"Expected list for {field}")
            for ref in refs:
                if field == "observations":
                    line(ref)
                elif not evidence(root if field == "code" else out, ref, field == "captures"):
                    missing.append(ref)
            if refs:
                rows.append(f"- {field} — {', '.join(refs)}")
        if not any(item.values()):
            missing.append("no evidence")
        if missing:
            missing_evidence[key] = missing
            rows.append("- UNVERIFIED — " + ", ".join(missing))
    return dict(coverage=round(100 * (len(targets) - len(missing_evidence)) / len(targets), 1),
                missing_evidence=missing_evidence, provisional=bool(missing_evidence)), rows


def decided(item):
    """The user's recorded answer for a finding: fix, later or keep."""
    decision = item.get("decision")
    if not decision:
        return None
    require(decision.get("choice") in ("fix", "later", "keep"), f"Unknown decision for {item['id']}")
    require(decision["choice"] == "fix" or decision.get("note"), f"Decision for {item['id']} needs a reason")
    return dict(choice=decision["choice"], note=line(decision["note"]) if decision.get("note") else "")


def on_github(url, settings):
    """Only issues in the configured GitHub repository can be read back."""
    return bool(settings["repo"] and re.fullmatch(
        f"https://github.com/{re.escape(settings['repo'])}/issues/[1-9][0-9]*", url))


def issue(item, extra, targets, root, missing_evidence, config):
    for field in ("id", "title", "target", "repro", "actual", "expected", "impact", "fix", "check", "severity"):
        line(item[field])
    source = line(item["source"]) if item.get("source") else None
    cause = line(item["cause"]) if item.get("cause") else "Not determined"
    require(bool(item["target"] in targets) != extra, "Finding in wrong scope list")
    settings = config["issues"]
    require(item["severity"] in config["severities"], f"Unknown severity: {item['severity']}")
    area = item.get("area")
    require(not config["areas"] or area in config["areas"], f"Unknown area: {area}")
    labels = [settings["severity_prefix"] + item["severity"]]
    if area:
        labels.append(settings["area_prefix"] + line(area))
    verified = (item.get("verified") is True and item["target"] not in missing_evidence
                and (source is None or evidence(root, source)))
    if verified:
        labels.append(settings["verified_label"])
    if extra:
        labels.append(settings["expansion_label"])
    url = item.get("url", "")
    require(not url or isinstance(url, str) and re.fullmatch(r"https?://\S+", url), "Issue link must be a URL")
    require(not (url and settings["repo"] and url.startswith("https://github.com/")) or on_github(url, settings),
            "Issue URL does not match issues.repo in config.json")
    status = "Verified" if verified else "Unverified"
    if source:
        cause = f"`{source}` — {cause}"
    body = f"""**Severity:** {item['severity']} · **Area:** {area or 'none'} · **Status:** {status}
**Related:** {line(item.get('related', 'none'))}

## Root cause
- {cause}

## Reproduction
- {item['target']} — {item['repro']}
- Observed — {item['actual']}
- Expected — {item['expected']}

## Impact
- {item['impact']}

## Suggested fix
- {item['fix']}

## Acceptance checks
- [ ] {item['check']}
- [ ] Replay the original scenario on affected surfaces and check for regressions.
"""
    return dict(id=item["id"], title=item["title"], labels=labels, body=body,
                url=url, status=status)


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def initialize(root, slug, scope):
    require(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug), "Use a lowercase audit slug")
    line(scope["brief"])
    require(isinstance(scope["targets"], dict) and scope["targets"], "No scope targets")
    for key, value in scope["targets"].items():
        line(key)
        line(value)
    base = root / AUDITS
    base.mkdir(exist_ok=True)
    numbers = [int(m[1]) for path in base.iterdir()
               if (m := re.match(r"^(\d+)-", path.name))]
    out = base / f"{max(numbers, default=0)+1:03d}-{slug}"
    out.mkdir()
    review = dict(reviews={}, findings=[], expansions=[])
    save(out / "scope.json", scope)
    save(out / "review.json", review)
    render(scope, review, root, out)
    return out


def github(draft, previous, sync, settings):
    url = draft["url"]
    if not url:
        return {"state": "DRAFT" if settings["repo"] else "LOCAL"}
    if not on_github(url, settings):
        return {"state": "LINKED"}
    if not sync:
        known = previous.get("state") not in (None, "DRAFT", "LOCAL", "LINKED")
        return {**previous, "state": previous["state"] if known else "UNKNOWN", "cached": True}
    try:
        reply = subprocess.run(
            ["gh", "issue", "view", url, "--json", "url,state,stateReason,labels"],
            check=True, capture_output=True, text=True, timeout=20)
        data = json.loads(reply.stdout)
        labels = {label["name"] for label in data["labels"]}
        expected = set(draft["labels"])
        expansion = settings["expansion_label"]
        state = data["state"]
        if (data["url"] != url or state not in ("OPEN", "CLOSED")
                or not expected <= labels
                or (expansion in labels) != (expansion in expected)
                or (state == "CLOSED" and data.get("stateReason") != "COMPLETED")):
            state = "CONFLICT"
        return {"state": state, "outside": expansion in labels, "checked": datetime.now(timezone.utc).isoformat()}
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        return {**previous, "state": "UNKNOWN"}


def snapshot(out, phase, result, review):
    history = out / "history"
    history.mkdir(exist_ok=True)
    baseline = history / "before.json"
    if phase == "before":
        require(not baseline.exists(), "Baseline already frozen")
        path = baseline
    else:
        require(baseline.exists(), "Freeze the baseline first")
        path = history / (datetime.now(timezone.utc).strftime("after-%Y%m%dT%H%M%S%fZ.json"))
    for item in result["reviews"].values():
        for name in item.get("captures", []):
            require(Path(name).parts[0] == phase and ".." not in Path(name).parts,
                    f"Expected captures under {phase}/")
    save(path, dict(result=result, review=review))


def render(scope, review, root, out, sync=False, phase=None):
    config = load_config(root)
    settings = config["issues"]
    targets = scope["targets"]
    require(isinstance(targets, dict) and targets, "No scope targets")
    digest = hashlib.sha256(json.dumps(scope, sort_keys=True).encode()).hexdigest()
    result_file = out / "audit-results.json"
    prior = json.loads(result_file.read_text(encoding="utf-8")) if result_file.exists() else {}
    if prior:
        require(prior["scope_hash"] == digest,
                "Scope changed. Keep the original brief or use a new authorized run.")
    baseline = out / "history/before.json"
    if baseline.exists():
        before = json.loads(baseline.read_text(encoding="utf-8"))["result"]
        require(before["scope_hash"] == digest, "Baseline scope mismatch")
    result, rows = examine(targets, review["reviews"], root, out)
    result.update(scope_hash=digest, scope=scope, reviews=review["reviews"], issues=[], expansions=[])
    summary = "findings and evidence" + (" (provisional)" if result["provisional"] else "")
    report = [f"# UI/UX audit — {summary}", line(scope["brief"]),
              f"Evidence coverage — {result['coverage']:.1f}%", *rows, "## Findings"]
    extras = ["# Scope expansions"]
    tasks = ["# In-scope tasks"]
    seen = set()
    urls = set()
    prior_extras = {d["id"] for d in prior.get("expansions", [])}
    previous = {d["id"]: d for key in ("issues", "expansions") for d in prior.get(key, [])}
    for group in ("findings", "expansions"):
        extra = group == "expansions"
        require(isinstance(review[group], list), "Expected finding list")
        for item in sorted(review[group], key=lambda x: (config["severities"].index(x["severity"])
                                                         if x["severity"] in config["severities"] else -1)):
            draft = issue(item, extra, targets, root, result["missing_evidence"], config)
            require(draft["id"] not in seen, "Duplicate root-cause ID")
            seen.add(draft["id"])
            old = previous.get(draft["id"], {})
            if old:
                require((old["id"] in prior_extras) == extra, "Scope classification changed")
                require(not old["url"] or draft["url"] == old["url"], "Issue link changed")
            if draft["url"]:
                require(draft["url"] not in urls, "Duplicate canonical issue")
                urls.add(draft["url"])
            remote = github(draft, old.get("github", {}), sync, settings)
            draft["github"] = remote
            result["expansions" if extra else "issues"].append(draft)
            title = f"{draft['title']} — {draft['url'] or 'Draft'}"
            title += " · " + remote["state"] + (" (cached)" if remote.get("cached") else "")
            dest = extras if extra else report
            dest.extend([f"### {title}", ", ".join(draft["labels"]),
                         draft["body"].replace("- [ ] ", "- ").replace("\n## ", "\n#### ")])
            if not extra and remote.get("outside"):
                extras.append(f"Scope label conflict — {title}. Reconcile before work.")
                continue
            if not extra:
                proof = item.get("resolution")
                passed = False
                if proof:
                    line(proof["test"])
                    revision = line(proof["revision"]) if proof.get("revision") else "uncommitted"
                    # Only a finding that says it is not visual may be closed without an "after" capture.
                    image = proof.get("after")
                    require(image or item.get("visual") is False, f"Resolution of {item['id']} needs an after/ capture")
                    if image:
                        require(line(image).startswith("after/") and ".." not in Path(image).parts,
                                "Expected after/ capture")
                    passed = (proof.get("passed") is True and draft["status"] == "Verified"
                              and (not image or evidence(out, image, True)))
                    title += " · ".join(["", revision, proof["test"], *([image] if image else [])])
                done = passed and remote["state"] in ("CLOSED", "LOCAL", "LINKED")
                if remote.get("cached"):
                    done = done and old.get("done") is True
                draft["done"] = done
                decision = draft["decision"] = decided(item)
                if decision:
                    title += f" · user decision: {decision['choice']}" + (f" ({decision['note']})" if decision["note"] else "")
                if decision and decision["choice"] != "fix" and not done:
                    tasks.append(f"- {draft['id']} · {title}")
                    continue
                tasks.append(f"- [{'x' if done else ' '}] {draft['id']} · {title} — {item['fix']} — {item['check']}")
    require(previous.keys() <= seen, "Keep existing findings and issue links during re-audit")
    if phase:
        snapshot(out, phase, result, review)
    for folder in ("before", "after"):
        (out / "captures" / folder).mkdir(parents=True, exist_ok=True)
    for name, content in (("audit-report", report), ("scope-expansion", extras), ("task-list", tasks)):
        (out / (name + ".md")).write_text("\n\n".join(content) + "\n", encoding="utf-8")
    result_file.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scope", nargs="?", type=Path)
    parser.add_argument("review", nargs="?", type=Path)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--out", type=Path)
    parser.add_argument("--setup", action="store_true", help="Create the project profile and config")
    parser.add_argument("--init", metavar="SLUG")
    parser.add_argument("--sync", action="store_true", help="Read linked GitHub issues")
    parser.add_argument("--snapshot", choices=["before", "after"])
    parser.add_argument("--dry-run", action="store_true", help="Stay offline (default)")
    args = parser.parse_args()
    try:
        root = args.root.resolve()
        require(not (args.sync and args.dry_run), "Dry runs are offline")
        if args.setup:
            setup(root)
            return
        if args.init:
            require(args.scope and not (args.review or args.out or args.sync or args.snapshot),
                    "Use --init SLUG scope.json")
            print(initialize(root, args.init, json.loads(args.scope.read_text(encoding="utf-8"))))
            return
        require(args.out, "Provide --out or --init")
        scope = args.scope or args.out / "scope.json"
        review = args.review or args.out / "review.json"
        render(json.loads(scope.read_text(encoding="utf-8")), json.loads(review.read_text(encoding="utf-8")),
               root, args.out, args.sync, args.snapshot)
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
