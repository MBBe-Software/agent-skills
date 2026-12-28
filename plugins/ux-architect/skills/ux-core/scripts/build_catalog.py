#!/usr/bin/env python3
"""Rebuild the `rules` array of rules_catalog.json from references/rules/d*.md.

The Markdown rule files are the single source for rule text and metadata. The
catalog's `divisions` and `archetypes` blocks are maintained by hand and are
left untouched.

    python3 build_catalog.py          # rewrite rules_catalog.json
    python3 build_catalog.py --check  # exit 1 if the catalog is out of date
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
CATALOG_PATH = SCRIPT_DIR / "rules_catalog.json"
RULES_DIR = SCRIPT_DIR.parent / "references" / "rules"

EVIDENCE_NEEDS = ("code", "render", "interaction")
DIVISION_RE = re.compile(r"^# (D\d) — ")
CATEGORY_RE = re.compile(r"^## (.+)$")
RULE_RE = re.compile(r"^### ((?:UX|GOV)-\d{3}) — (.+)$")
META_RE = re.compile(r"^`(Must|Contextual)` · `([^`]+)` · `(P[0-3])` · evidence `([a-z]+)`$")


class RuleFormatError(Exception):
    pass


def parse_rule_file(path: Path) -> list[dict[str, Any]]:
    division = ""
    category = ""
    rules: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    body: list[str] = []

    def close() -> None:
        nonlocal current, body
        if current is None:
            return
        paragraphs = [p.strip() for p in "\n".join(body).split("\n\n") if p.strip()]
        if not paragraphs or not META_RE.match(paragraphs[0]):
            raise RuleFormatError(f"{path.name}: {current['id']} is missing its metadata line")
        strictness, archetypes, severity, evidence = META_RE.match(paragraphs[0]).groups()
        if evidence not in EVIDENCE_NEEDS:
            raise RuleFormatError(f"{path.name}: {current['id']} has unknown evidence need '{evidence}'")
        statement: list[str] = []
        why = ""
        example = ""
        for para in paragraphs[1:]:
            flat = " ".join(para.split())
            if flat.startswith("**Why:**"):
                why = flat[len("**Why:**"):].strip()
            elif flat.startswith("**Example:**"):
                example = flat[len("**Example:**"):].strip()
            else:
                statement.append(flat)
        if not statement or not why:
            raise RuleFormatError(f"{path.name}: {current['id']} needs both a statement and a **Why:** paragraph")
        current.update(
            {
                "strictness": strictness,
                "archetypes": [a.strip() for a in archetypes.split(",")],
                "default_severity": severity,
                "evidence": evidence,
                "statement": " ".join(statement),
                "why": why,
            }
        )
        if example:
            current["example"] = example
        rules.append(current)
        current = None
        body = []

    for line in path.read_text(encoding="utf-8").splitlines():
        if m := DIVISION_RE.match(line):
            division = m.group(1)
            continue
        if m := RULE_RE.match(line):
            close()
            if not division or not category:
                raise RuleFormatError(f"{path.name}: {m.group(1)} appears before a division or category heading")
            rule_id = m.group(1)
            current = {
                "id": rule_id,
                "part": "part2-governance" if rule_id.startswith("GOV-") else "part1-product",
                "division": division,
                "category": category,
                "title": m.group(2).strip(),
            }
            continue
        if m := CATEGORY_RE.match(line):
            close()
            category = m.group(1).strip()
            continue
        if current is not None:
            body.append(line)
    close()
    return rules


def build_rules() -> list[dict[str, Any]]:
    files = sorted(RULES_DIR.glob("d*.md"))
    if not files:
        raise RuleFormatError(f"No rule files found in {RULES_DIR}")
    rules: list[dict[str, Any]] = []
    for path in files:
        rules.extend(parse_rule_file(path))
    ids = [r["id"] for r in rules]
    duplicates = sorted({i for i in ids if ids.count(i) > 1})
    if duplicates:
        raise RuleFormatError(f"Duplicate rule IDs: {', '.join(duplicates)}")
    key_order = (
        "id", "part", "division", "category", "strictness", "archetypes",
        "default_severity", "evidence", "title", "statement", "why", "example",
    )
    ordered = [{k: r[k] for k in key_order if k in r} for r in rules]
    return sorted(ordered, key=lambda r: (r["id"].startswith("GOV-"), r["id"]))


def render_catalog(catalog: dict[str, Any]) -> str:
    lines = ["{"]
    for key in ("schema_version", "divisions", "archetypes"):
        value = json.dumps(catalog[key], indent=2, ensure_ascii=False).replace("\n", "\n  ")
        lines.append(f"  {json.dumps(key)}: {value},")
    lines.append('  "rules": [')
    rules = catalog["rules"]
    for idx, rule in enumerate(rules):
        comma = "," if idx < len(rules) - 1 else ""
        lines.append(f"    {json.dumps(rule, ensure_ascii=False)}{comma}")
    lines.extend(["  ]", "}"])
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    try:
        catalog["rules"] = build_rules()
    except RuleFormatError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    rendered = render_catalog(catalog)
    if "--check" in argv:
        if CATALOG_PATH.read_text(encoding="utf-8") != rendered:
            print("rules_catalog.json is out of date; run build_catalog.py", file=sys.stderr)
            return 1
        print(f"rules_catalog.json is up to date ({len(catalog['rules'])} rules)")
        return 0
    CATALOG_PATH.write_text(rendered, encoding="utf-8")
    print(f"Wrote {len(catalog['rules'])} rules to {CATALOG_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
