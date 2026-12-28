#!/usr/bin/env python3
"""Deterministic CLI managing the `.ui_audit` Obsidian Vault, mindmap, and tracker.

Zero third-party dependencies (Python 3 stdlib only).
Single source of truth for audit data: `<repo>/.ui_audit/.state/audit_state.json`.
Hand-authored documents (`PROJECT.md`, `05_Design/`, `06_Evidence/`) are scaffolded once
and never rewritten.
"""

from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
import unicodedata
from typing import Any, Iterator

try:
    import fcntl
except ImportError:  # pragma: no cover - Windows
    fcntl = None  # type: ignore[assignment]
try:
    import msvcrt
except ImportError:  # pragma: no cover - POSIX
    msvcrt = None  # type: ignore[assignment]


SCHEMA_VERSION = "1.0.0"
VAULT_DIR_NAME = ".ui_audit"
STATE_REL_PATH = Path(".state") / "audit_state.json"
LOCK_REL_PATH = Path(".state") / ".vault.lock"
CATALOG_PATH = Path(__file__).resolve().parent / "rules_catalog.json"
ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"

# Hand-authored documents: created once from the templates in assets/, then left alone.
AUTHORED_FILES = {
    "PROJECT.md": "PROJECT.md",
    "05_Design/DESIGN.md": "DESIGN.md",
    "05_Design/COMPONENTS.md": "COMPONENTS.md",
}
EVIDENCE_DIR = "06_Evidence"
IMAGE_SUFFIXES = (".png", ".jpg", ".jpeg", ".webp", ".gif")
EVIDENCE_NEEDS = ("code", "render", "interaction")
PROJECT_RULE_RE = re.compile(r"PRJ-\d{3,}")

SEVERITIES = ("P0", "P1", "P2", "P3")
SEVERITY_ORDER = {sev: idx for idx, sev in enumerate(SEVERITIES)}
SEVERITY_LABELS = {
    "P0": "Critical",
    "P1": "High",
    "P2": "Medium",
    "P3": "Low",
}
SEVERITY_TAGS = {
    "P0": "p0-critical",
    "P1": "p1-high",
    "P2": "p2-medium",
    "P3": "p3-low",
}
SEVERITY_CANVAS_COLORS = {
    "P0": "1",  # Red
    "P1": "2",  # Orange
    "P2": "3",  # Yellow
    "P3": "5",  # Cyan
}

STATUSES = ("open", "in_progress", "verified", "wont_fix", "deferred")
ACTIVE_STATUSES = ("open", "in_progress")
EVIDENCE_LEVELS = ("live-verified", "visual-only", "static-code")
PARTS = ("part1-product", "part2-governance")
PART_ORDER = {"part1-product": 0, "part2-governance": 1}
FREQUENCIES = ("high", "medium", "low")
ENVIRONMENTS = ("desktop", "mobile", "both")

MANAGED_NOTE_DIRS = (
    "01_Inventory",
    "02_Issues",
    "03_Tracker",
    "04_Rules_And_Divisions",
)

TRANSLIT_TABLE = str.maketrans(
    {
        "ğ": "g",
        "Ğ": "g",
        "ü": "u",
        "Ü": "u",
        "ş": "s",
        "Ş": "s",
        "ı": "i",
        "İ": "i",
        "ö": "o",
        "Ö": "o",
        "ç": "c",
        "Ç": "c",
        "ß": "ss",
    }
)

INTERNAL_GITIGNORE = """# Transient audit caches & raw captures (keep vault markdown, canvas & state versionable)
.cache/
raw-screenshots/
.state/.vault.lock
.obsidian/workspace.json
.obsidian/workspace-mobile.json
.DS_Store
"""


class VaultError(Exception):
    """Structured CLI error with exit code."""

    def __init__(self, message: str, exit_code: int = 1) -> None:
        super().__init__(message)
        self.exit_code = exit_code


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_catalog() -> dict[str, Any]:
    if not CATALOG_PATH.is_file():
        raise VaultError(f"Rules catalog missing at {CATALOG_PATH}", exit_code=2)
    with CATALOG_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def merge_project_rules(catalog: dict[str, Any], repo: str | None) -> None:
    """Append the project's own rules (PRJ-###) to the catalog so every command can cite them."""
    if not repo:
        return
    state_path = Path(repo).expanduser() / VAULT_DIR_NAME / STATE_REL_PATH
    if not state_path.is_file():
        return
    try:
        state = json.loads(state_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return  # load_state reports corruption with a proper error later
    extra = state.get("project_rules") if isinstance(state, dict) else None
    if isinstance(extra, list):
        known = {r["id"] for r in catalog["rules"]}
        catalog["rules"].extend(r for r in extra if isinstance(r, dict) and r.get("id") not in known)


def normalize_single_line(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def id_sort_key(item_id: str) -> tuple[str, int, str]:
    match = re.fullmatch(r"([A-Z]+)-(\d+)", item_id)
    if match:
        return (match.group(1), int(match.group(2)), item_id)
    return (item_id, 0, item_id)


def slugify(text: str, max_len: int = 48) -> str:
    cleaned = text.translate(TRANSLIT_TABLE)
    normalized = unicodedata.normalize("NFKD", cleaned).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", normalized).strip("-").lower()
    if not slug:
        slug = "item"
    return slug[:max_len].rstrip("-") or "item"


def yaml_quote(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def md_escape_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\r", " ").replace("\n", " ").strip()


def md_inline_code(value: str) -> str:
    cleaned = value.replace("\r", " ").replace("\n", " ")
    max_ticks = max((len(m.group(0)) for m in re.finditer(r"`+", cleaned)), default=0)
    fence = "`" * (max_ticks + 1)
    if cleaned.startswith("`") or cleaned.endswith("`") or (cleaned.startswith(" ") and cleaned.endswith(" ") and cleaned.strip()):
        return f"{fence} {cleaned} {fence}"
    return f"{fence}{cleaned}{fence}"


def wikilink_alias_safe(value: str) -> str:
    cleaned = value.replace("|", "/").replace("[", "(").replace("]", ")").replace("\r", " ").replace("\n", " ")
    return re.sub(r"\s+", " ", cleaned).strip()


def mermaid_safe(text: str, max_len: int = 56) -> str:
    cleaned = re.sub(r'[\[\]\(\)\{\}"\'`<>:#|;\\/%~]+', " ", text)
    cleaned = re.sub(r"-{2,}", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" -")
    if len(cleaned) > max_len:
        cleaned = cleaned[: max_len - 3].rstrip(" -") + "..."
    return cleaned or "Untitled"


def strip_non_link_markdown(content: str) -> str:
    # 1) Strip leading YAML frontmatter
    stripped = re.sub(r"\A---\n.*?\n---(?:\n|\Z)", "", content, count=1, flags=re.DOTALL)
    # 2) Strip fenced code blocks (``` or ~~~)
    stripped = re.sub(r"(?m)^[ \t]*(`{3,}|~{3,})[^\n]*\n.*?^[ \t]*\1[ \t]*$", "", stripped, flags=re.DOTALL)
    # 3) Strip inline code spans (`...`, ``...``, etc.)
    stripped = re.sub(r"(`+)(?!`)(?:(?!\1).)*?\1", "", stripped, flags=re.DOTALL)
    return stripped


def known_vault_link_targets(state: dict[str, Any], catalog: dict[str, Any]) -> set[str]:
    targets = {
        "00_Home",
        "00_Home.md",
        "00_Mindmap",
        "00_Mindmap.md",
        "00_Mindmap.canvas",
        "01_Inventory/_Index",
        "01_Inventory/_Index.md",
        "02_Issues/_Index",
        "02_Issues/_Index.md",
        "03_Tracker/_Index",
        "03_Tracker/_Index.md",
        "03_Tracker/Resolution_Board",
        "03_Tracker/Resolution_Board.md",
        "03_Tracker/Fix_Log",
        "03_Tracker/Fix_Log.md",
        "04_Rules_And_Divisions/_Index",
        "04_Rules_And_Divisions/_Index.md",
    }
    for page in state["pages"]:
        rel = page_note_rel(page)
        targets.add(rel)
        targets.add(rel[:-3])
    for iss in state["issues"]:
        rel = issue_note_rel(iss)
        targets.add(rel)
        targets.add(rel[:-3])
    for div_id in catalog["divisions"]:
        rel = division_note_rel(catalog, div_id)
        targets.add(rel)
        targets.add(rel[:-3])
    return targets


_CODE_SPLIT_RE = re.compile(
    r"^[ \t]*(`{3,}|~{3,})[^\n]*\n.*?^[ \t]*\1[ \t]*$|(`+)(?!`)(?:(?!\2).)*?\2",
    flags=re.DOTALL | re.MULTILINE,
)
_PROSE_WIKILINK_RE = re.compile(r"(?<!\\)\[\[([^\]]+)\]\]")


def md_escape_prose_wikilinks(text: str, valid_targets: set[str]) -> str:
    if "[[" not in text:
        return text

    def escape_chunk(chunk: str) -> str:
        def repl(match: re.Match[str]) -> str:
            inner = match.group(1)
            base = inner.split("|", 1)[0].split("#", 1)[0].rstrip("\\").strip()
            if base in valid_targets or f"{base}.md" in valid_targets:
                return match.group(0)
            return r"\[\[" + inner + r"\]\]"

        return _PROSE_WIKILINK_RE.sub(repl, chunk)

    parts: list[str] = []
    pos = 0
    for m in _CODE_SPLIT_RE.finditer(text):
        if m.start() > pos:
            parts.append(escape_chunk(text[pos : m.start()]))
        parts.append(m.group(0))
        pos = m.end()
    if pos < len(text):
        parts.append(escape_chunk(text[pos:]))
    return "".join(parts)


def parse_csv_list(raw: str | None) -> list[str]:
    if not raw:
        return []
    seen: list[str] = []
    for item in raw.split(","):
        val = item.strip()
        if val and val not in seen:
            seen.append(val)
    return seen


def normalize_list(raw: Any) -> list[str]:
    if raw is None:
        return []
    if isinstance(raw, str):
        return parse_csv_list(raw)
    if isinstance(raw, list):
        out: list[str] = []
        for item in raw:
            val = str(item).strip()
            if val and val not in out:
                out.append(val)
        return out
    raise VaultError(f"Expected list or comma-separated string, got {type(raw).__name__}", exit_code=2)


def atomic_write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        with tmp.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)
        os.replace(tmp, path)
    except Exception:
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass
        raise


def atomic_write_json(path: Path, data: Any) -> None:
    rendered = json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    atomic_write_text(path, rendered)


def vault_root_for(repo: str) -> Path:
    repo_path = Path(repo).expanduser().resolve()
    if not repo_path.exists() or not repo_path.is_dir():
        raise VaultError(f"Repository path does not exist or is not a directory: {repo_path}", exit_code=2)
    return repo_path / VAULT_DIR_NAME


@contextmanager
def vault_lock(vault_root: Path) -> Iterator[None]:
    lock_path = vault_root / LOCK_REL_PATH
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    fh = lock_path.open("a+", encoding="utf-8")
    try:
        if fcntl is not None:
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        elif msvcrt is not None:  # pragma: no cover - Windows
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_LOCK, 1)
        yield
    finally:
        if fcntl is not None:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
        elif msvcrt is not None:  # pragma: no cover - Windows
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
        fh.close()


def load_state(vault_root: Path) -> dict[str, Any]:
    state_path = vault_root / STATE_REL_PATH
    if not state_path.is_file():
        raise VaultError(
            f"Vault not initialized at {vault_root}. Run `ux_vault.py init --repo <path>` first.",
            exit_code=1,
        )
    try:
        with state_path.open("r", encoding="utf-8") as fh:
            state = json.load(fh)
    except json.JSONDecodeError as exc:
        raise VaultError(f"Corrupt audit_state.json at {state_path}: {exc}", exit_code=1) from exc
    if not isinstance(state, dict) or "pages" not in state or "issues" not in state:
        raise VaultError(f"Invalid audit_state.json structure at {state_path}", exit_code=1)
    return state


def save_state(vault_root: Path, state: dict[str, Any]) -> None:
    state["pages"] = sorted(state["pages"], key=lambda p: id_sort_key(p["id"]))
    state["issues"] = sorted(state["issues"], key=lambda i: id_sort_key(i["id"]))
    atomic_write_json(vault_root / STATE_REL_PATH, state)


def page_note_rel(page: dict[str, Any]) -> str:
    return f"01_Inventory/{page['id']}_{page['slug']}.md"


def format_wikilink(target: str, alias: str, in_table: bool = False) -> str:
    safe_alias = wikilink_alias_safe(alias)
    sep = "\\|" if in_table else "|"
    return f"[[{target}{sep}{safe_alias}]]"


def page_wikilink(page: dict[str, Any], in_table: bool = False) -> str:
    target = page_note_rel(page)[:-3]
    return format_wikilink(target, f"{page['id']}: {page['name']}", in_table=in_table)


def issue_note_rel(issue: dict[str, Any]) -> str:
    return f"02_Issues/{issue['id']}_{issue['slug']}.md"


def issue_wikilink(issue: dict[str, Any], include_severity: bool = False, in_table: bool = False) -> str:
    target = issue_note_rel(issue)[:-3]
    prefix = f"({issue['severity']}) " if include_severity else ""
    return format_wikilink(target, f"{prefix}{issue['id']}: {issue['title']}", in_table=in_table)


def division_note_rel(catalog: dict[str, Any], division_id: str) -> str:
    div = catalog["divisions"][division_id]
    return f"04_Rules_And_Divisions/{div['file']}"


def division_wikilink(catalog: dict[str, Any], division_id: str, in_table: bool = False) -> str:
    div = catalog["divisions"][division_id]
    target = division_note_rel(catalog, division_id)[:-3]
    return format_wikilink(target, f"{division_id}: {div['name']}", in_table=in_table)


def next_counter_id(state: dict[str, Any], kind: str, prefix: str, existing_ids: set[str]) -> str:
    counter = int(state["counters"].get(kind, 0))
    while True:
        counter += 1
        candidate = f"{prefix}-{counter:03d}"
        if candidate not in existing_ids:
            state["counters"][kind] = counter
            return candidate


def bump_counter_for_explicit_id(state: dict[str, Any], kind: str, prefix: str, explicit_id: str) -> None:
    match = re.fullmatch(rf"{re.escape(prefix)}-(\d+)", explicit_id)
    if match:
        num = int(match.group(1))
        if num > int(state["counters"].get(kind, 0)):
            state["counters"][kind] = num


def validate_page_payload(
    raw: dict[str, Any],
    catalog: dict[str, Any],
    existing_ids: set[str],
    state: dict[str, Any],
    allow_update: bool = False,
    existing_page: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], bool]:
    valid_archetypes = set(catalog["archetypes"])
    explicit_id = str(raw.get("id", "")).strip().upper()
    is_update = False
    if explicit_id:
        if not re.fullmatch(r"PG-\d{3,}", explicit_id):
            raise VaultError(f"Invalid page ID '{explicit_id}'. Expected format PG-001.")
        if explicit_id in existing_ids:
            if not allow_update:
                raise VaultError(f"Duplicate page ID '{explicit_id}'.")
            is_update = True
        page_id = explicit_id
        bump_counter_for_explicit_id(state, "page", "PG", page_id)
    else:
        page_id = next_counter_id(state, "page", "PG", existing_ids)

    base = existing_page if (is_update and existing_page is not None) else None

    name_raw = raw.get("name")
    name = normalize_single_line(str(name_raw if name_raw is not None else (base["name"] if base else "")))
    route_raw = raw.get("route")
    route = normalize_single_line(str(route_raw if route_raw is not None else (base["route"] if base else "")))
    if not name:
        raise VaultError("Page `name` must be non-empty.")
    if not route:
        raise VaultError(f"Page '{name}' must specify a non-empty `route` or screen identifier.")

    raw_arch = raw.get("archetypes")
    if raw_arch is None:
        archetypes = list(base["archetypes"]) if base else ["All"]
    else:
        archetypes = normalize_list(raw_arch) or ["All"]
    bad_arch = [a for a in archetypes if a not in valid_archetypes]
    if bad_arch:
        raise VaultError(
            f"Unknown page archetypes {bad_arch}. Allowed: {', '.join(catalog['archetypes'])}"
        )

    raw_freq = raw.get("frequency")
    frequency = str(raw_freq if raw_freq is not None else (base["frequency"] if base else "medium")).strip().lower()
    if frequency not in FREQUENCIES:
        raise VaultError(f"Invalid frequency '{frequency}'. Allowed: {', '.join(FREQUENCIES)}")

    raw_env = raw.get("environment")
    environment = str(raw_env if raw_env is not None else (base["environment"] if base else "both")).strip().lower()
    if environment not in ENVIRONMENTS:
        raise VaultError(f"Invalid environment '{environment}'. Allowed: {', '.join(ENVIRONMENTS)}")

    raw_ev = raw.get("evidence_level") if "evidence_level" in raw else raw.get("evidence")
    evidence_level = str(
        raw_ev if raw_ev is not None else (base["evidence_level"] if base else "static-code")
    ).strip().lower()
    if evidence_level not in EVIDENCE_LEVELS:
        raise VaultError(f"Invalid evidence_level '{evidence_level}'. Allowed: {', '.join(EVIDENCE_LEVELS)}")

    if "source_files" in raw and raw["source_files"] is not None:
        source_files = normalize_list(raw["source_files"])
    elif "files" in raw and raw["files"] is not None:
        source_files = normalize_list(raw["files"])
    else:
        source_files = list(base["source_files"]) if base else []

    if "states" in raw and raw["states"] is not None:
        states = normalize_list(raw["states"]) or ["default"]
    else:
        states = list(base["states"]) if base else ["default"]

    if "notes" in raw and raw["notes"] is not None:
        notes = str(raw["notes"]).strip()
    else:
        notes = base["notes"] if base else ""

    now = utc_now()
    created_at = str(raw.get("created_at") or (base["created_at"] if base else now))
    page = {
        "id": page_id,
        "slug": slugify(name),
        "name": name,
        "route": route,
        "archetypes": sorted(archetypes),
        "frequency": frequency,
        "environment": environment,
        "source_files": sorted(source_files),
        "states": states,
        "evidence_level": evidence_level,
        "notes": notes,
        "created_at": created_at,
        "updated_at": now,
    }
    return page, is_update


def derive_and_validate_issue_part(
    requested_part: str | None,
    rules: list[str],
    division: str,
    rule_map: dict[str, dict[str, Any]],
) -> str:
    rule_parts = {rule_map[r]["part"] for r in rules}
    if len(rule_parts) > 1:
        raise VaultError(
            f"Issue cannot mix Part I (UX-*) and Part II (GOV-*) rules in a single record: {rules}. "
            "File Product UX and Design Governance findings separately."
        )
    inferred_part = next(iter(rule_parts))
    if requested_part:
        part = requested_part.strip().lower()
        if part not in PARTS:
            raise VaultError(f"Invalid part '{part}'. Allowed: {', '.join(PARTS)}")
        if part != inferred_part:
            raise VaultError(
                f"Issue part '{part}' conflicts with rules {rules} which belong to '{inferred_part}'."
            )
    else:
        part = inferred_part

    if part == "part2-governance" and division != "D5":
        raise VaultError(
            f"Governance findings (`part2-governance`) are owned exclusively by division D5, not '{division}'."
        )
    return part


def normalize_screenshots(raw: Any, vault_root: Path | None) -> list[str]:
    """Vault-relative image paths cited as evidence. They must exist, so a note never embeds a missing image."""
    shots: list[str] = []
    for item in normalize_list(raw):
        rel = item.replace("\\", "/").strip()
        if rel.startswith(f"{VAULT_DIR_NAME}/"):
            rel = rel[len(VAULT_DIR_NAME) + 1 :]
        if not rel or rel.startswith("/") or ".." in Path(rel).parts or any(c in rel for c in "[]|#^"):
            raise VaultError(f"Screenshot path '{item}' must be a plain path relative to {VAULT_DIR_NAME}/.")
        if not rel.startswith(f"{EVIDENCE_DIR}/") or not rel.lower().endswith(IMAGE_SUFFIXES):
            raise VaultError(
                f"Screenshot '{item}' must be an image under {VAULT_DIR_NAME}/{EVIDENCE_DIR}/ "
                f"({', '.join(IMAGE_SUFFIXES)})."
            )
        if vault_root is not None and not (vault_root / rel).is_file():
            raise VaultError(f"Screenshot file not found: {VAULT_DIR_NAME}/{rel}")
        if rel not in shots:
            shots.append(rel)
    return sorted(shots)


def issue_dedupe_key(issue: dict[str, Any]) -> tuple[str, str, tuple[str, ...], str]:
    norm_title = normalize_single_line(issue["title"]).lower()
    return (
        issue["page_id"],
        issue["division"],
        tuple(sorted(issue["rules"])),
        norm_title,
    )


def validate_issue_payload(
    raw: dict[str, Any],
    catalog: dict[str, Any],
    rule_map: dict[str, dict[str, Any]],
    page_ids: set[str],
    existing_issue_ids: set[str],
    state: dict[str, Any],
    pending_batch_ids: set[str] | None = None,
    vault_root: Path | None = None,
) -> dict[str, Any]:
    title = normalize_single_line(str(raw.get("title", "")))
    if not title:
        raise VaultError("Issue `title` must be non-empty.")

    page_id = str(raw.get("page_id") or raw.get("page") or "").strip().upper()
    if not page_id:
        raise VaultError(f"Issue '{title}' must specify `page_id` (e.g. PG-001 or GLOBAL).")
    if page_id != "GLOBAL" and page_id not in page_ids:
        raise VaultError(
            f"Unknown page_id '{page_id}'. Known pages: {', '.join(sorted(page_ids, key=id_sort_key)) or '(none)'}"
        )

    division = str(raw.get("division", "")).strip().upper()
    if division not in catalog["divisions"]:
        raise VaultError(f"Invalid division '{division}'. Allowed: {', '.join(sorted(catalog['divisions']))}")

    severity = str(raw.get("severity", "")).strip().upper()
    if severity not in SEVERITIES:
        raise VaultError(f"Invalid severity '{severity}'. Allowed: {', '.join(SEVERITIES)}")

    status = str(raw.get("status", "open")).strip().lower()
    if status not in STATUSES:
        raise VaultError(f"Invalid status '{status}'. Allowed: {', '.join(STATUSES)}")

    rules = [r.upper() for r in normalize_list(raw.get("rules"))]
    if not rules:
        raise VaultError(f"Issue '{title}' must reference at least one constitution rule ID (e.g. UX-039).")
    unknown_rules = [r for r in rules if r not in rule_map]
    if unknown_rules:
        raise VaultError(f"Unknown rule IDs: {', '.join(unknown_rules)}")

    owning_divisions = {rule_map[r]["division"] for r in rules}
    if division not in owning_divisions:
        raise VaultError(
            f"Division '{division}' does not own any of the cited rules {rules} "
            f"(owned by: {', '.join(sorted(owning_divisions))})."
        )

    part = derive_and_validate_issue_part(raw.get("part"), rules, division, rule_map)

    evidence_level = str(raw.get("evidence_level") or raw.get("evidence") or "").strip().lower()
    if evidence_level not in EVIDENCE_LEVELS:
        raise VaultError(
            f"Invalid evidence_level '{evidence_level}'. Allowed: {', '.join(EVIDENCE_LEVELS)}"
        )

    evidence_detail = str(raw.get("evidence_detail", "")).strip()
    if not evidence_detail:
        raise VaultError(
            f"Issue '{title}' must include concrete `evidence_detail` (file:line, selector, or screenshot proof)."
        )

    summary = str(raw.get("summary", "")).strip()
    recommendation = str(raw.get("recommendation", "")).strip()
    if not summary:
        raise VaultError(f"Issue '{title}' must include non-empty `summary`.")
    if not recommendation:
        raise VaultError(f"Issue '{title}' must include non-empty `recommendation`.")

    source_files = sorted(normalize_list(raw.get("source_files") or raw.get("files")))
    related_issues = sorted(
        (r.upper() for r in normalize_list(raw.get("related_issues") or raw.get("related"))),
        key=id_sort_key,
    )
    known_related = existing_issue_ids | (pending_batch_ids or set())
    unknown_related = [r for r in related_issues if r not in known_related]
    if unknown_related:
        raise VaultError(f"Unknown related issue IDs: {', '.join(unknown_related)}")

    verification_evidence = str(raw.get("verification_evidence", "")).strip()
    verification_level = str(raw.get("verification_level", "")).strip().lower()
    if verification_level and verification_level not in EVIDENCE_LEVELS:
        raise VaultError(f"Invalid verification_level '{verification_level}'. Allowed: {', '.join(EVIDENCE_LEVELS)}")
    if status == "verified":
        if not verification_evidence:
            raise VaultError("Issues with status `verified` require non-empty `verification_evidence`.")
        if not verification_level:
            raise VaultError(
                f"Issues with status `verified` require explicit `verification_level` ({', '.join(EVIDENCE_LEVELS)})."
            )

    explicit_id = str(raw.get("id", "")).strip().upper()
    if explicit_id:
        if not re.fullmatch(r"ISS-\d{3,}", explicit_id):
            raise VaultError(f"Invalid issue ID '{explicit_id}'. Expected format ISS-001.")
        if explicit_id in existing_issue_ids:
            raise VaultError(f"Duplicate issue ID '{explicit_id}'.")
        issue_id = explicit_id
        bump_counter_for_explicit_id(state, "issue", "ISS", issue_id)
    else:
        issue_id = next_counter_id(state, "issue", "ISS", existing_issue_ids)

    if issue_id in related_issues:
        raise VaultError(f"Issue '{issue_id}' cannot reference itself in `related_issues`.")

    commit_sha = normalize_single_line(str(raw.get("commit_sha") or raw.get("commit") or ""))
    now = utc_now()
    init_event: dict[str, Any] = {
        "at": now,
        "event": "created",
        "status": status,
        "note": f"Recorded by {division} ({evidence_level})",
    }
    if status == "verified":
        init_event["verification_level"] = verification_level
        init_event["verification_evidence"] = verification_evidence
        if commit_sha:
            init_event["commit_sha"] = commit_sha

    return {
        "id": issue_id,
        "slug": slugify(title),
        "part": part,
        "division": division,
        "page_id": page_id,
        "severity": severity,
        "status": status,
        "title": title,
        "rules": sorted(rules),
        "evidence_level": evidence_level,
        "evidence_detail": evidence_detail,
        "screenshots": normalize_screenshots(raw.get("screenshots"), vault_root),
        "source_files": source_files,
        "summary": summary,
        "recommendation": recommendation,
        "related_issues": related_issues,
        "verification_evidence": verification_evidence,
        "verification_level": verification_level,
        "commit_sha": commit_sha,
        "files_changed": sorted(normalize_list(raw.get("files_changed"))),
        "history": [init_event],
        "created_at": now,
        "updated_at": now,
    }


def validate_coverage_entry(
    raw: Any,
    catalog: dict[str, Any],
    rule_map: dict[str, dict[str, Any]],
    page_ids: set[str],
    wrapper_division: str,
) -> dict[str, Any]:
    """One auditor's record of what it actually looked at for one page."""
    if not isinstance(raw, dict):
        raise VaultError("Each coverage entry must be an object.", exit_code=2)
    page_id = str(raw.get("page_id") or raw.get("page") or "").strip().upper()
    if page_id != "GLOBAL" and page_id not in page_ids:
        raise VaultError(f"Coverage entry references unknown page_id '{page_id}'.")
    division = str(raw.get("division") or wrapper_division).strip().upper()
    if division not in catalog["divisions"]:
        raise VaultError(f"Coverage entry for {page_id} has invalid division '{division}'.")
    evidence_level = str(raw.get("evidence_level") or raw.get("evidence") or "").strip().lower()
    if evidence_level not in EVIDENCE_LEVELS:
        raise VaultError(
            f"Coverage entry for {page_id}/{division} has invalid evidence_level '{evidence_level}'. "
            f"Allowed: {', '.join(EVIDENCE_LEVELS)}"
        )
    not_assessed = sorted({r.upper() for r in normalize_list(raw.get("not_assessed"))}, key=id_sort_key)
    unknown = [r for r in not_assessed if r not in rule_map]
    if unknown:
        raise VaultError(f"Coverage entry for {page_id}/{division} lists unknown rule IDs: {', '.join(unknown)}")
    return {
        "page_id": page_id,
        "division": division,
        "evidence_level": evidence_level,
        "checked": str(raw.get("checked", "")).strip(),
        "not_assessed": not_assessed,
        "note": str(raw.get("note", "")).strip(),
        "at": utc_now(),
    }


def coverage_gaps(state: dict[str, Any], catalog: dict[str, Any]) -> list[str]:
    """Page × division pairs nobody has reported on. An empty findings list means nothing without this."""
    seen = {(c["page_id"], c["division"]) for c in state.get("coverage", [])}
    return [
        f"{page['id']}/{div}"
        for page in state["pages"]
        for div in sorted(catalog["divisions"])
        if (page["id"], div) not in seen
    ]


def render_coverage_md(state: dict[str, Any], catalog: dict[str, Any]) -> str:
    pages_by_id = {p["id"]: p for p in state["pages"]}
    entries = sorted(
        state.get("coverage", []),
        key=lambda c: (c["page_id"] == "GLOBAL", id_sort_key(c["page_id"]), c["division"]),
    )
    gaps = coverage_gaps(state, catalog)
    lines = [
        "---",
        "generated_by: ux-vault",
        "type: coverage",
        f"updated_at: {yaml_quote(state['project']['updated_at'])}",
        "tags:",
        "  - ux-audit",
        "  - tracker",
        "---",
        "",
        "# Audit Coverage",
        "",
        "Navigation: [[00_Home|Home]] · [[03_Tracker/_Index|Resolution Tracker]] · [[01_Inventory/_Index|Page Inventory]]",
        "",
        "What each division actually examined, and at what evidence level. A page with no findings is only",
        "clean for the divisions and rules listed here as assessed.",
        "",
        "| Page | Division | Evidence | Examined | Not assessed | Note |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for c in entries:
        page_cell = (
            "GLOBAL"
            if c["page_id"] == "GLOBAL" or c["page_id"] not in pages_by_id
            else page_wikilink(pages_by_id[c["page_id"]], in_table=True)
        )
        lines.append(
            f"| {page_cell} | {division_wikilink(catalog, c['division'], in_table=True)} | "
            f"`{c['evidence_level']}` | {md_escape_cell(c['checked']) or '—'} | "
            f"{', '.join(f'`{r}`' for r in c['not_assessed']) or '—'} | {md_escape_cell(c['note']) or '—'} |"
        )
    if not entries:
        lines.append("| — | — | — | No coverage recorded yet | — | — |")
    lines.extend(["", f"## Not Yet Examined ({len(gaps)})", ""])
    if gaps:
        lines.append(", ".join(f"`{g}`" for g in gaps))
    else:
        lines.append("Every inventoried page has a coverage record from every division.")
    lines.append("")
    return "\n".join(lines)


def issue_sort_key(issue: dict[str, Any]) -> tuple[int, int, int, tuple[str, int, str]]:
    status_rank = 0 if issue["status"] == "in_progress" else (1 if issue["status"] == "open" else 2)
    return (
        status_rank,
        PART_ORDER[issue["part"]],
        SEVERITY_ORDER[issue["severity"]],
        id_sort_key(issue["id"]),
    )


def build_obsidian_configs() -> dict[str, Any]:
    app_json = {
        "alwaysUpdateLinks": True,
        "newLinkFormat": "shortest",
        "readableLineLength": True,
        "showLineNumber": False,
        "strictLineBreaks": False,
        "useMarkdownLinks": False,
    }
    core_plugins = {
        "backlink": True,
        "canvas": True,
        "command-palette": True,
        "file-explorer": True,
        "global-search": True,
        "graph": True,
        "outgoing-link": True,
        "outline": True,
        "page-preview": True,
        "switcher": True,
        "tag-pane": True,
    }
    graph_json = {
        "collapse-filter": False,
        "search": "",
        "showTags": True,
        "showAttachments": False,
        "hideUnresolved": False,
        "showOrphans": True,
        "collapse-color-groups": False,
        "colorGroups": [
            {"query": "file:00_Home OR file:00_Mindmap", "color": {"a": 1, "rgb": 9133302}},
            {"query": "path:04_Rules_And_Divisions", "color": {"a": 1, "rgb": 6514417}},
            {"query": "path:01_Inventory", "color": {"a": 1, "rgb": 960233}},
            {"query": "path:03_Tracker", "color": {"a": 1, "rgb": 6583435}},
            {"query": "tag:#status-verified", "color": {"a": 1, "rgb": 1096065}},
            {"query": "tag:#status-wont-fix OR tag:#status-deferred", "color": {"a": 1, "rgb": 9741240}},
            {"query": "tag:#p0-critical", "color": {"a": 1, "rgb": 15680580}},
            {"query": "tag:#p1-high", "color": {"a": 1, "rgb": 16347926}},
            {"query": "tag:#p2-medium", "color": {"a": 1, "rgb": 15381256}},
            {"query": "tag:#p3-low", "color": {"a": 1, "rgb": 1358006}},
        ],
        "collapse-display": False,
        "showArrow": True,
        "textFadeMultiplier": 0,
        "nodeSizeMultiplier": 1.1,
        "lineSizeMultiplier": 1.0,
        "collapse-forces": False,
        "centerStrength": 0.45,
        "repelStrength": 12.0,
        "linkStrength": 1.0,
        "linkDistance": 220,
        "scale": 1.0,
        "close": False,
    }
    return {
        "app.json": app_json,
        "core-plugins.json": core_plugins,
        "graph.json": graph_json,
    }


def compute_metrics(state: dict[str, Any]) -> dict[str, Any]:
    pages = state["pages"]
    issues = state["issues"]
    by_part = {
        part: {
            "total": 0,
            "open": 0,
            "in_progress": 0,
            "verified": 0,
            "wont_fix": 0,
            "deferred": 0,
            "by_severity": {s: 0 for s in SEVERITIES},
            "open_by_severity": {s: 0 for s in SEVERITIES},
        }
        for part in PARTS
    }
    by_evidence = {lvl: 0 for lvl in EVIDENCE_LEVELS}
    by_division = {f"D{i}": {"total": 0, "open": 0, "verified": 0} for i in range(1, 6)}

    for iss in issues:
        pstat = by_part[iss["part"]]
        pstat["total"] += 1
        pstat[iss["status"]] += 1
        pstat["by_severity"][iss["severity"]] += 1
        if iss["status"] in ACTIVE_STATUSES:
            pstat["open_by_severity"][iss["severity"]] += 1
        by_evidence[iss["evidence_level"]] += 1
        dstat = by_division[iss["division"]]
        dstat["total"] += 1
        if iss["status"] in ACTIVE_STATUSES:
            dstat["open"] += 1
        elif iss["status"] == "verified":
            dstat["verified"] += 1

    return {
        "pages_total": len(pages),
        "issues_total": len(issues),
        "by_part": by_part,
        "by_evidence": by_evidence,
        "by_division": by_division,
    }


def render_home_md(state: dict[str, Any], catalog: dict[str, Any]) -> str:
    proj = state["project"]
    metrics = compute_metrics(state)
    p1 = metrics["by_part"]["part1-product"]
    p2 = metrics["by_part"]["part2-governance"]
    active_issues = sorted(
        [i for i in state["issues"] if i["status"] in ACTIVE_STATUSES],
        key=issue_sort_key,
    )

    lines = [
        "---",
        "generated_by: ux-vault",
        "type: hub",
        f"project: {yaml_quote(proj['name'])}",
        f"stack: {yaml_quote(proj.get('stack', ''))}",
        f"working_language: {yaml_quote(proj.get('working_language', 'en'))}",
        f"updated_at: {yaml_quote(proj['updated_at'])}",
        "tags:",
        "  - ux-audit",
        "  - moc",
        "---",
        "",
        f"# UX Audit Vault — {proj['name']}",
        "",
        f"- **Stack**: {proj.get('stack') or 'Not specified'}",
        f"- **Working Language**: `{proj.get('working_language', 'en')}`",
        f"- **Last Updated**: `{proj['updated_at']}`",
        "",
        "## Quick Navigation",
        "",
        "- [[00_Mindmap.canvas|Interactive Visual Mindmap (Obsidian Canvas)]]",
        "- [[00_Mindmap|Markdown & Mermaid Mindmap]]",
        "- [[01_Inventory/_Index|Page Inventory]]",
        "- [[02_Issues/_Index|Issues Catalog (Part I & Part II)]]",
        "- [[03_Tracker/_Index|Resolution Tracker]] · [[03_Tracker/Resolution_Board|Priority Board]] · [[03_Tracker/Fix_Log|Fix Log]]",
        "- [[03_Tracker/Coverage|Audit Coverage]]",
        "- [[04_Rules_And_Divisions/_Index|5 Audit Divisions & Rules]]",
        "- [[PROJECT|Project Profile, References & Rule Adjustments]] · "
        "[[05_Design/DESIGN|Design Contract]] · [[05_Design/COMPONENTS|Component Catalog]]",
        "",
        "## Health Summary (Part I Product UX vs. Part II Governance)",
        "",
        "| Scope | Total | Open / In Progress | Verified | P0 Active | P1 Active | P2 Active | P3 Active |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        (
            f"| **Part I — Product UX** | {p1['total']} | {p1['open'] + p1['in_progress']} | "
            f"{p1['verified']} | {p1['open_by_severity']['P0']} | {p1['open_by_severity']['P1']} | "
            f"{p1['open_by_severity']['P2']} | {p1['open_by_severity']['P3']} |"
        ),
        (
            f"| **Part II — Design Governance** | {p2['total']} | {p2['open'] + p2['in_progress']} | "
            f"{p2['verified']} | {p2['open_by_severity']['P0']} | {p2['open_by_severity']['P1']} | "
            f"{p2['open_by_severity']['P2']} | {p2['open_by_severity']['P3']} |"
        ),
        "",
        f"- **Discovered Pages / Screens**: `{metrics['pages_total']}`",
        (
            f"- **Evidence Breakdown**: `live-verified`: {metrics['by_evidence']['live-verified']} · "
            f"`visual-only`: {metrics['by_evidence']['visual-only']} · "
            f"`static-code`: {metrics['by_evidence']['static-code']}"
        ),
        "",
        "## Specialist Divisions",
        "",
        "| Division | Scope | Active Issues | Verified | Total |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for div_id in sorted(catalog["divisions"]):
        div = catalog["divisions"][div_id]
        dstat = metrics["by_division"][div_id]
        lines.append(
            f"| {division_wikilink(catalog, div_id, in_table=True)} | {md_escape_cell(div['focus'])} | "
            f"{dstat['open']} | {dstat['verified']} | {dstat['total']} |"
        )

    lines.extend(["", "## Top Active Priority Queue", ""])
    if active_issues:
        for iss in active_issues[:10]:
            part_badge = "Product UX" if iss["part"] == "part1-product" else "Governance"
            lines.append(
                f"- `{iss['status']}` · **{iss['severity']}** ({part_badge}, `{iss['division']}`) — "
                f"{issue_wikilink(iss)} (`{iss['evidence_level']}`)"
            )
        if len(active_issues) > 10:
            lines.append(
                f"- _...and {len(active_issues) - 10} more active issues in [[03_Tracker/Resolution_Board|Priority Board]]._"
            )
    else:
        lines.append("- No active open issues.")
    lines.append("")
    return "\n".join(lines)


def render_mindmap_md(state: dict[str, Any], catalog: dict[str, Any]) -> str:
    proj = state["project"]
    issues_by_page: dict[str, list[dict[str, Any]]] = {}
    issues_by_div: dict[str, list[dict[str, Any]]] = {d: [] for d in sorted(catalog["divisions"])}
    for iss in state["issues"]:
        issues_by_page.setdefault(iss["page_id"], []).append(iss)
        issues_by_div[iss["division"]].append(iss)

    lines = [
        "---",
        "generated_by: ux-vault",
        "type: mindmap",
        f"project: {yaml_quote(proj['name'])}",
        f"updated_at: {yaml_quote(proj['updated_at'])}",
        "tags:",
        "  - ux-audit",
        "  - mindmap",
        "---",
        "",
        f"# {proj['name']} — UX Audit Mindmap",
        "",
        "> Open [[00_Mindmap.canvas|00_Mindmap.canvas]] for the interactive Obsidian Canvas view, "
        "or toggle the Obsidian Mind Map / Markmap plugin on the tree below. Home: [[00_Home|00_Home]].",
        "",
        "## 1. Specialist Divisions",
        "",
    ]
    for div_id in sorted(catalog["divisions"]):
        div_issues = sorted(issues_by_div[div_id], key=issue_sort_key)
        lines.append(f"- {division_wikilink(catalog, div_id)} (`{len(div_issues)}` issues)")
        for iss in div_issues:
            lines.append(f"  - {issue_wikilink(iss, include_severity=True)} (`{iss['status']}`)")

    lines.extend(["", "## 2. Page Inventory & Linked Issues", ""])
    if state["pages"]:
        for page in state["pages"]:
            p_issues = sorted(issues_by_page.get(page["id"], []), key=issue_sort_key)
            lines.append(
                f"- {page_wikilink(page)} — {md_inline_code(page['route'])} (`{len(p_issues)}` issues)"
            )
            for iss in p_issues:
                lines.append(f"  - {issue_wikilink(iss, include_severity=True)} (`{iss['status']}`)")
    else:
        lines.append("- [[01_Inventory/_Index|No pages discovered yet]]")

    global_issues = sorted(issues_by_page.get("GLOBAL", []), key=issue_sort_key)
    if global_issues:
        lines.append(f"- [[02_Issues/_Index|Global / Cross-Cutting]] (`{len(global_issues)}` issues)")
        for iss in global_issues:
            lines.append(f"  - {issue_wikilink(iss, include_severity=True)} (`{iss['status']}`)")

    lines.extend(
        [
            "",
            "## 3. Resolution Tracker",
            "",
            "- [[03_Tracker/_Index|Tracker Overview]]",
            "- [[03_Tracker/Resolution_Board|Priority Resolution Board]]",
            "- [[03_Tracker/Fix_Log|Verification & Fix Log]]",
            "",
            "## 4. Native Mermaid Overview",
            "",
            "```mermaid",
            "mindmap",
            f"  root(({mermaid_safe(proj['name'])}))",
            "    Divisions",
        ]
    )
    for div_id in sorted(catalog["divisions"]):
        div = catalog["divisions"][div_id]
        div_issues = issues_by_div[div_id]
        open_cnt = sum(1 for i in div_issues if i["status"] in ACTIVE_STATUSES)
        lines.append(f"      {div_id} {mermaid_safe(div['name'], 34)} {open_cnt} open")

    lines.append("    Pages")
    if state["pages"]:
        for page in state["pages"]:
            p_issues = sorted(issues_by_page.get(page["id"], []), key=issue_sort_key)
            lines.append(f"      {page['id']} {mermaid_safe(page['name'], 32)}")
            for iss in p_issues[:6]:
                lines.append(
                    f"        {iss['severity']} {iss['id']} {mermaid_safe(iss['title'], 30)}"
                )
            if len(p_issues) > 6:
                lines.append(f"        and {len(p_issues) - 6} more issues")
    else:
        lines.append("      No pages inventoried yet")

    if global_issues:
        lines.append("    Global Findings")
        for iss in global_issues[:6]:
            lines.append(f"      {iss['severity']} {iss['id']} {mermaid_safe(iss['title'], 30)}")
        if len(global_issues) > 6:
            lines.append(f"      and {len(global_issues) - 6} more global issues")

    metrics = compute_metrics(state)
    p1 = metrics["by_part"]["part1-product"]
    p2 = metrics["by_part"]["part2-governance"]
    lines.extend(
        [
            "    Tracker",
            f"      Product UX {p1['open'] + p1['in_progress']} active {p1['verified']} verified",
            f"      Governance {p2['open'] + p2['in_progress']} active {p2['verified']} verified",
            "```",
            "",
        ]
    )
    return "\n".join(lines)


def render_mindmap_canvas(state: dict[str, Any], catalog: dict[str, Any]) -> dict[str, Any]:
    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []

    def add_edge(
        edge_id: str,
        from_node: str,
        to_node: str,
        from_side: str,
        to_side: str,
        color: str | None = None,
        label: str | None = None,
    ) -> None:
        edge: dict[str, Any] = {
            "id": edge_id,
            "fromNode": from_node,
            "toNode": to_node,
            "fromSide": from_side,
            "toSide": to_side,
        }
        if color:
            edge["color"] = color
        if label:
            edge["label"] = label
        edges.append(edge)

    # Top-Center: Markdown/Mermaid Mindmap companion above Hub (zero edge crossing)
    hub_id = "node-hub"
    nodes.append(
        {
            "id": "node-mindmap-md",
            "type": "file",
            "file": "00_Mindmap.md",
            "x": 0,
            "y": -130,
            "width": 360,
            "height": 80,
            "color": "6",
        }
    )

    # Center Hub
    nodes.append(
        {
            "id": hub_id,
            "type": "file",
            "file": "00_Home.md",
            "x": 0,
            "y": 0,
            "width": 360,
            "height": 220,
            "color": "6",
        }
    )
    add_edge("edge-hub-mindmap", hub_id, "node-mindmap-md", "top", "bottom", color="6")

    # Center-Bottom: Resolution Tracker Group (cleanly chained top-to-bottom)
    tracker_group_y = 320
    nodes.append(
        {
            "id": "group-tracker",
            "type": "group",
            "label": "Resolution Tracker",
            "x": -30,
            "y": tracker_group_y - 50,
            "width": 420,
            "height": 370,
        }
    )
    tracker_files = [
        ("node-tracker-index", "03_Tracker/_Index.md", "5"),
        ("node-tracker-board", "03_Tracker/Resolution_Board.md", "2"),
        ("node-tracker-log", "03_Tracker/Fix_Log.md", "4"),
    ]
    for idx, (nid, fpath, color) in enumerate(tracker_files):
        nodes.append(
            {
                "id": nid,
                "type": "file",
                "file": fpath,
                "x": 0,
                "y": tracker_group_y + idx * 100,
                "width": 360,
                "height": 80,
                "color": color,
            }
        )
    add_edge("edge-hub-tracker", hub_id, "node-tracker-index", "bottom", "top", color="5")
    add_edge("edge-tracker-board", "node-tracker-index", "node-tracker-board", "bottom", "top", color="2")
    add_edge("edge-tracker-log", "node-tracker-board", "node-tracker-log", "bottom", "top", color="4")

    # Left Column: 5 Divisions Group
    div_ids = sorted(catalog["divisions"])
    div_h = 90
    div_gap = 24
    div_total_h = len(div_ids) * div_h + (len(div_ids) - 1) * div_gap
    div_start_y = -(div_total_h // 2) + 80
    nodes.append(
        {
            "id": "group-divisions",
            "type": "group",
            "label": "5 Specialist Divisions",
            "x": -650,
            "y": div_start_y - 60,
            "width": 440,
            "height": div_total_h + 100,
        }
    )
    for idx, div_id in enumerate(div_ids):
        nid = f"node-div-{div_id}"
        nodes.append(
            {
                "id": nid,
                "type": "file",
                "file": division_note_rel(catalog, div_id),
                "x": -620,
                "y": div_start_y + idx * (div_h + div_gap),
                "width": 380,
                "height": div_h,
                "color": "5",
            }
        )
        add_edge(f"edge-div-{div_id}-hub", nid, hub_id, "right", "left", color="5")

    # Right & Far-Right Columns: Pages -> Issues (dynamic non-overlapping vertical stacking)
    issues_by_page: dict[str, list[dict[str, Any]]] = {}
    for iss in state["issues"]:
        issues_by_page.setdefault(iss["page_id"], []).append(iss)
    for key in issues_by_page:
        issues_by_page[key] = sorted(issues_by_page[key], key=issue_sort_key)

    page_entries: list[tuple[str, str, list[dict[str, Any]]]] = []
    for page in state["pages"]:
        page_entries.append((f"node-page-{page['id']}", page_note_rel(page), issues_by_page.get(page["id"], [])))
    if issues_by_page.get("GLOBAL"):
        page_entries.append(("node-page-GLOBAL", "02_Issues/_Index.md", issues_by_page["GLOBAL"]))

    if not page_entries:
        nodes.append(
            {
                "id": "node-inv-index",
                "type": "file",
                "file": "01_Inventory/_Index.md",
                "x": 540,
                "y": -60,
                "width": 360,
                "height": 110,
                "color": "5",
            }
        )
        nodes.append(
            {
                "id": "node-iss-index",
                "type": "file",
                "file": "02_Issues/_Index.md",
                "x": 540,
                "y": 90,
                "width": 360,
                "height": 110,
                "color": "2",
            }
        )
        add_edge("edge-hub-inv", hub_id, "node-inv-index", "right", "left", color="5")
        add_edge("edge-hub-iss", hub_id, "node-iss-index", "right", "left", color="2")
    else:
        iss_h = 74
        iss_gap = 18
        page_h = 96
        row_gap = 36

        row_blocks: list[tuple[str, str, list[dict[str, Any]], int]] = []
        total_height = 0
        for nid, fpath, plist in page_entries:
            iss_stack_h = len(plist) * iss_h + max(0, len(plist) - 1) * iss_gap if plist else 0
            block_h = max(page_h, iss_stack_h)
            row_blocks.append((nid, fpath, plist, block_h))
            total_height += block_h
        total_height += max(0, len(row_blocks) - 1) * row_gap

        cursor_y = -(total_height // 2) + 80
        page_group_top = cursor_y - 60

        nodes.append(
            {
                "id": "group-pages",
                "type": "group",
                "label": "Page Inventory",
                "x": 510,
                "y": page_group_top,
                "width": 420,
                "height": total_height + 100,
            }
        )
        if state["issues"]:
            nodes.append(
                {
                    "id": "group-issues",
                    "type": "group",
                    "label": "Detected Issues (Color = Severity / Status)",
                    "x": 1070,
                    "y": page_group_top,
                    "width": 440,
                    "height": total_height + 100,
                }
            )

        for nid, fpath, plist, block_h in row_blocks:
            page_y = cursor_y + (block_h - page_h) // 2
            nodes.append(
                {
                    "id": nid,
                    "type": "file",
                    "file": fpath,
                    "x": 540,
                    "y": page_y,
                    "width": 360,
                    "height": page_h,
                    "color": "5" if nid != "node-page-GLOBAL" else "6",
                }
            )
            add_edge(f"edge-hub-{nid}", hub_id, nid, "right", "left", color="5")

            for i_idx, iss in enumerate(plist):
                inid = f"node-iss-{iss['id']}"
                iy = cursor_y + i_idx * (iss_h + iss_gap)
                if iss["status"] == "verified":
                    icolor: str | None = "4"
                elif iss["status"] in ("wont_fix", "deferred"):
                    icolor = None
                else:
                    icolor = SEVERITY_CANVAS_COLORS[iss["severity"]]
                iss_node: dict[str, Any] = {
                    "id": inid,
                    "type": "file",
                    "file": issue_note_rel(iss),
                    "x": 1100,
                    "y": iy,
                    "width": 380,
                    "height": iss_h,
                }
                if icolor is not None:
                    iss_node["color"] = icolor
                nodes.append(iss_node)
                add_edge(
                    f"edge-{nid}-{inid}",
                    nid,
                    inid,
                    "right",
                    "left",
                    color=icolor,
                    label=f"{iss['severity']} {iss['division']}",
                )

            cursor_y += block_h + row_gap

    return {"nodes": nodes, "edges": edges}


def render_inventory_index(state: dict[str, Any]) -> str:
    issues_by_page: dict[str, list[dict[str, Any]]] = {}
    for iss in state["issues"]:
        issues_by_page.setdefault(iss["page_id"], []).append(iss)

    lines = [
        "---",
        "generated_by: ux-vault",
        "type: index",
        "section: inventory",
        f"updated_at: {yaml_quote(state['project']['updated_at'])}",
        "tags:",
        "  - ux-audit",
        "  - inventory",
        "---",
        "",
        "# Page & Screen Inventory",
        "",
        "Back to [[00_Home|Home]] · [[00_Mindmap.canvas|Mindmap Canvas]] · [[02_Issues/_Index|Issues Index]]",
        "",
    ]
    if not state["pages"]:
        lines.append("_No pages registered yet. Run `ux_vault.py page add` or `ux_vault.py page import`._")
        lines.append("")
        return "\n".join(lines)

    lines.extend(
        [
            "| Page | Route | Archetypes | Freq / Env | Evidence | Active Issues | Total Issues |",
            "| --- | --- | --- | --- | --- | ---: | ---: |",
        ]
    )
    for page in state["pages"]:
        plist = issues_by_page.get(page["id"], [])
        active_cnt = sum(1 for i in plist if i["status"] in ACTIVE_STATUSES)
        lines.append(
            f"| {page_wikilink(page, in_table=True)} | {md_escape_cell(md_inline_code(page['route']))} | "
            f"{md_escape_cell(', '.join(page['archetypes']))} | "
            f"`{page['frequency']}` / `{page['environment']}` | "
            f"`{page['evidence_level']}` | {active_cnt} | {len(plist)} |"
        )
    lines.append("")
    return "\n".join(lines)


def render_page_note(page: dict[str, Any], state: dict[str, Any], catalog: dict[str, Any]) -> str:
    page_issues = sorted(
        [i for i in state["issues"] if i["page_id"] == page["id"]],
        key=issue_sort_key,
    )
    lines = [
        "---",
        "generated_by: ux-vault",
        "type: page",
        f"id: {yaml_quote(page['id'])}",
        f"name: {yaml_quote(page['name'])}",
        f"route: {yaml_quote(page['route'])}",
        f"frequency: {yaml_quote(page['frequency'])}",
        f"environment: {yaml_quote(page['environment'])}",
        f"evidence_level: {yaml_quote(page['evidence_level'])}",
        "archetypes:",
    ]
    for arch in page["archetypes"]:
        lines.append(f"  - {yaml_quote(arch)}")
    lines.extend(
        [
            "tags:",
            "  - ux-audit",
            "  - page",
            f"  - evidence-{page['evidence_level']}",
            "---",
            "",
            f"# {page['id']}: {page['name']}",
            "",
            "Navigation: [[00_Home|Home]] · [[01_Inventory/_Index|Page Inventory]] · [[00_Mindmap.canvas|Mindmap]]",
            "",
            "## Screen Profile (Meta-Rule M1)",
            "",
            f"- **Route / Screen**: {md_inline_code(page['route'])}",
            f"- **Archetypes**: {', '.join(f'`{a}`' for a in page['archetypes'])}",
            f"- **Usage Frequency**: `{page['frequency']}`",
            f"- **Target Environment**: `{page['environment']}`",
            f"- **Evidence Level**: `{page['evidence_level']}`",
            f"- **Known Visual States**: {', '.join(md_inline_code(s) for s in page['states'])}",
            "",
        ]
    )
    if page["notes"]:
        valid_targets = known_vault_link_targets(state, catalog)
        lines.extend(["## Context Notes", "", md_escape_prose_wikilinks(page["notes"], valid_targets), ""])

    lines.extend(["## Source Files", ""])
    if page["source_files"]:
        for sf in page["source_files"]:
            lines.append(f"- {md_inline_code(sf)}")
    else:
        lines.append("- _No source files recorded._")

    lines.extend(["", "## Linked Issues", ""])
    if page_issues:
        lines.extend(
            [
                "| Issue | Part | Division | Severity | Status | Evidence | Rules |",
                "| --- | --- | --- | --- | --- | --- | --- |",
            ]
        )
        for iss in page_issues:
            part_lbl = "Part I" if iss["part"] == "part1-product" else "Part II"
            lines.append(
                f"| {issue_wikilink(iss, in_table=True)} | {part_lbl} | "
                f"{division_wikilink(catalog, iss['division'], in_table=True)} | "
                f"**{iss['severity']}** | `{iss['status']}` | `{iss['evidence_level']}` | "
                f"{', '.join(f'`{r}`' for r in iss['rules'])} |"
            )
    else:
        lines.append("- No issues recorded for this page yet.")
    lines.append("")
    return "\n".join(lines)


def render_issues_index(state: dict[str, Any], catalog: dict[str, Any]) -> str:
    pages_by_id = {p["id"]: p for p in state["pages"]}
    part1 = sorted([i for i in state["issues"] if i["part"] == "part1-product"], key=issue_sort_key)
    part2 = sorted([i for i in state["issues"] if i["part"] == "part2-governance"], key=issue_sort_key)

    def render_table(items: list[dict[str, Any]]) -> list[str]:
        if not items:
            return ["_No findings in this section._", ""]
        out = [
            "| Issue | Page | Division | Severity | Status | Evidence | Rules |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
        for iss in items:
            if iss["page_id"] == "GLOBAL":
                page_cell = format_wikilink("01_Inventory/_Index", "GLOBAL", in_table=True)
            else:
                page_cell = page_wikilink(pages_by_id[iss["page_id"]], in_table=True)
            out.append(
                f"| {issue_wikilink(iss, in_table=True)} | {page_cell} | "
                f"{division_wikilink(catalog, iss['division'], in_table=True)} | "
                f"**{iss['severity']}** | `{iss['status']}` | `{iss['evidence_level']}` | "
                f"{', '.join(f'`{r}`' for r in iss['rules'])} |"
            )
        out.append("")
        return out

    lines = [
        "---",
        "generated_by: ux-vault",
        "type: index",
        "section: issues",
        f"updated_at: {yaml_quote(state['project']['updated_at'])}",
        "tags:",
        "  - ux-audit",
        "  - issues",
        "---",
        "",
        "# Issues Catalog",
        "",
        "Back to [[00_Home|Home]] · [[03_Tracker/Resolution_Board|Priority Board]] · [[00_Mindmap.canvas|Mindmap]]",
        "",
        f"## Part I — Product UX/UI Findings ({len(part1)})",
        "",
        *render_table(part1),
        f"## Part II — Design & Engineering Governance Findings ({len(part2)})",
        "",
        "> Tracked separately from user-facing Product UX defects so repository governance maturity never distorts Product UX scores.",
        "",
        *render_table(part2),
    ]
    return "\n".join(lines)


def render_issue_note(
    issue: dict[str, Any],
    state: dict[str, Any],
    catalog: dict[str, Any],
    rule_map: dict[str, dict[str, Any]],
) -> str:
    pages_by_id = {p["id"]: p for p in state["pages"]}
    issues_by_id = {i["id"]: i for i in state["issues"]}
    page_link = (
        "[[01_Inventory/_Index|GLOBAL (Cross-Cutting)]]"
        if issue["page_id"] == "GLOBAL"
        else page_wikilink(pages_by_id[issue["page_id"]])
    )

    lines = [
        "---",
        "generated_by: ux-vault",
        "type: issue",
        f"id: {yaml_quote(issue['id'])}",
        f"title: {yaml_quote(issue['title'])}",
        f"part: {yaml_quote(issue['part'])}",
        f"division: {yaml_quote(issue['division'])}",
        f"page_id: {yaml_quote(issue['page_id'])}",
        f"severity: {yaml_quote(issue['severity'])}",
        f"status: {yaml_quote(issue['status'])}",
        f"evidence_level: {yaml_quote(issue['evidence_level'])}",
        "rules:",
    ]
    for r in issue["rules"]:
        lines.append(f"  - {yaml_quote(r)}")
    lines.extend(
        [
            "tags:",
            "  - ux-audit",
            "  - issue",
            f"  - {SEVERITY_TAGS[issue['severity']]}",
            f"  - status-{issue['status'].replace('_', '-')}",
            f"  - division-{issue['division'].lower()}",
            f"  - {issue['part']}",
            f"  - evidence-{issue['evidence_level']}",
            "---",
            "",
            f"# {issue['id']}: {issue['title']}",
            "",
            (
                "Navigation: [[00_Home|Home]] · [[02_Issues/_Index|Issues]] · "
                "[[03_Tracker/Resolution_Board|Resolution Board]] · "
                f"{page_link} · {division_wikilink(catalog, issue['division'])}"
            ),
            "",
            "## Classification",
            "",
            f"- **Part**: `{issue['part']}`",
            f"- **Division**: {division_wikilink(catalog, issue['division'])}",
            f"- **Page / Scope**: {page_link}",
            f"- **Severity**: **{issue['severity']} ({SEVERITY_LABELS[issue['severity']]})**",
            f"- **Status**: `{issue['status']}`",
            f"- **Evidence Level**: `{issue['evidence_level']}`",
            "",
            "## Violated Constitution Rules",
            "",
        ]
    )
    for r in issue["rules"]:
        rule = rule_map[r]
        lines.append(
            f"- **`{r}`** `[{rule['strictness']}]` — {rule['title']} "
            f"({division_wikilink(catalog, rule['division'])})"
        )

    valid_targets = known_vault_link_targets(state, catalog)
    lines.extend(
        [
            "",
            "## Problem Summary",
            "",
            md_escape_prose_wikilinks(issue["summary"], valid_targets),
            "",
            "## Concrete Evidence",
            "",
            md_escape_prose_wikilinks(issue["evidence_detail"], valid_targets),
            "",
        ]
    )
    if issue.get("screenshots"):
        lines.append("### Screenshots")
        lines.append("")
        for shot in issue["screenshots"]:
            lines.append(f"![[{shot}]]")
        lines.append("")
    if issue["source_files"]:
        lines.append("### Source Files")
        lines.append("")
        for sf in issue["source_files"]:
            lines.append(f"- {md_inline_code(sf)}")
        lines.append("")

    lines.extend(
        ["## Root-Cause Recommendation", "", md_escape_prose_wikilinks(issue["recommendation"], valid_targets), ""]
    )

    if issue["related_issues"]:
        lines.extend(["## Related Issues", ""])
        for rel_id in issue["related_issues"]:
            if rel_id in issues_by_id:
                lines.append(f"- {issue_wikilink(issues_by_id[rel_id], include_severity=True)}")
        lines.append("")

    if issue["verification_evidence"] or issue["commit_sha"] or issue["files_changed"]:
        lines.extend(["## Resolution & Verification", ""])
        if issue["verification_level"]:
            lines.append(f"- **Verification Level**: `{issue['verification_level']}`")
        if issue["commit_sha"]:
            lines.append(f"- **Commit**: {md_inline_code(issue['commit_sha'])}")
        if issue["verification_evidence"]:
            lines.append(
                f"- **Verification Evidence**: {md_escape_prose_wikilinks(issue['verification_evidence'], valid_targets)}"
            )
        if issue["files_changed"]:
            lines.append(
                "- **Files Changed**: " + ", ".join(md_inline_code(f) for f in issue["files_changed"])
            )
        lines.append("")

    lines.extend(["## Audit Trail", ""])
    for ev in issue["history"]:
        lines.append(
            f"- `{ev['at']}` — **{ev['event']}** (`{ev['status']}`): "
            f"{md_escape_prose_wikilinks(ev['note'], valid_targets)}"
        )
    lines.append("")
    return "\n".join(lines)


def render_tracker_files(state: dict[str, Any], catalog: dict[str, Any]) -> dict[str, str]:
    metrics = compute_metrics(state)
    p1 = metrics["by_part"]["part1-product"]
    p2 = metrics["by_part"]["part2-governance"]
    all_sorted = sorted(state["issues"], key=issue_sort_key)

    by_status: dict[str, list[dict[str, Any]]] = {s: [] for s in STATUSES}
    for iss in all_sorted:
        by_status[iss["status"]].append(iss)

    total = metrics["issues_total"]
    resolved_cnt = len(by_status["verified"]) + len(by_status["wont_fix"])
    pct = int(round((resolved_cnt / total) * 100)) if total else 100

    index_lines = [
        "---",
        "generated_by: ux-vault",
        "type: tracker",
        f"updated_at: {yaml_quote(state['project']['updated_at'])}",
        "tags:",
        "  - ux-audit",
        "  - tracker",
        "---",
        "",
        "# Resolution Tracker",
        "",
        "Back to [[00_Home|Home]] · [[03_Tracker/Resolution_Board|Resolution Board]] · [[03_Tracker/Fix_Log|Fix Log]] · [[00_Mindmap.canvas|Mindmap]]",
        "",
        f"- **Completion**: `{resolved_cnt}/{total}` (`{pct}%`)",
        f"- **Product UX Active**: `{p1['open'] + p1['in_progress']}` · **Verified**: `{p1['verified']}`",
        f"- **Governance Active**: `{p2['open'] + p2['in_progress']}` · **Verified**: `{p2['verified']}`",
        "",
        "| Status | Count |",
        "| --- | ---: |",
    ]
    for st in STATUSES:
        index_lines.append(f"| `{st}` | {len(by_status[st])} |")

    for st in STATUSES:
        index_lines.extend(["", f"## Status: `{st}` ({len(by_status[st])})", ""])
        if by_status[st]:
            for iss in by_status[st]:
                box = "x" if st == "verified" else " "
                index_lines.append(
                    f"- [{box}] {issue_wikilink(iss, include_severity=True)} — "
                    f"{division_wikilink(catalog, iss['division'])} (`{iss['part']}`)"
                )
        else:
            index_lines.append("_None._")
    index_lines.append("")

    # Priority Resolution Board
    board_lines = [
        "---",
        "generated_by: ux-vault",
        "type: tracker-board",
        f"updated_at: {yaml_quote(state['project']['updated_at'])}",
        "tags:",
        "  - ux-audit",
        "  - tracker",
        "---",
        "",
        "# Priority Resolution Board",
        "",
        "Back to [[00_Home|Home]] · [[03_Tracker/_Index|Tracker Overview]] · [[03_Tracker/Fix_Log|Fix Log]]",
        "",
        "> Ordered strictly by execution priority: `in_progress` first -> Part I Product UX before Part II Governance -> `P0 -> P1 -> P2 -> P3`.",
        "",
    ]
    for part_id, part_heading in (
        ("part1-product", "Part I — Product UX Queue"),
        ("part2-governance", "Part II — Design Governance Queue"),
    ):
        board_lines.extend([f"## {part_heading}", ""])
        part_active = [
            i for i in all_sorted if i["part"] == part_id and i["status"] in ACTIVE_STATUSES
        ]
        if not part_active:
            board_lines.extend(["_All items resolved or no findings recorded._", ""])
            continue
        for sev in SEVERITIES:
            sev_items = [i for i in part_active if i["severity"] == sev]
            if not sev_items:
                continue
            board_lines.extend([f"### {sev} — {SEVERITY_LABELS[sev]} ({len(sev_items)})", ""])
            for iss in sev_items:
                tag = " *(IN PROGRESS)*" if iss["status"] == "in_progress" else ""
                board_lines.append(
                    f"- [ ] {issue_wikilink(iss)}{tag} — `{iss['division']}` · `{iss['evidence_level']}`"
                )
            board_lines.append("")

    # Fix Log (chronological disposition & reopen audit trail using per-event snapshots)
    log_entries: list[tuple[str, int, dict[str, Any], dict[str, Any]]] = []
    disposition_statuses = ("verified", "wont_fix", "deferred")
    for iss in state["issues"]:
        for ev_idx, ev in enumerate(iss["history"]):
            ev_type = ev.get("event", "")
            ev_status = ev.get("status", "")
            from_status = ev.get("from_status", "")
            is_disposition = ev_type in ("created", "status_changed") and ev_status in disposition_statuses
            is_reopen = ev_type == "status_changed" and from_status in disposition_statuses and ev_status in ACTIVE_STATUSES
            if is_disposition or is_reopen:
                log_entries.append((ev["at"], ev_idx, iss, ev))
    log_entries.sort(key=lambda item: (item[0], id_sort_key(item[2]["id"]), item[1]))

    log_lines = [
        "---",
        "generated_by: ux-vault",
        "type: fix-log",
        f"updated_at: {yaml_quote(state['project']['updated_at'])}",
        "tags:",
        "  - ux-audit",
        "  - tracker",
        "---",
        "",
        "# Resolution & Verification Fix Log",
        "",
        "Back to [[00_Home|Home]] · [[03_Tracker/_Index|Tracker Overview]] · [[03_Tracker/Resolution_Board|Priority Board]]",
        "",
    ]
    if not log_entries:
        log_lines.append("_No verified fixes or dispositions logged yet._")
    else:
        log_lines.extend(
            [
                "| Timestamp | Issue | Status | Verification | Commit | Note |",
                "| --- | --- | --- | --- | --- | --- |",
            ]
        )
        valid_targets = known_vault_link_targets(state, catalog)
        for ts, _ev_idx, iss, ev in log_entries:
            ev_status = ev["status"]
            has_snapshot = any(
                k in ev for k in ("verification_level", "verification_evidence", "commit_sha")
            )
            if ev_status == "verified":
                vlevel = ev.get("verification_level") or (
                    iss["verification_level"] if (not has_snapshot and iss["status"] == "verified") else ""
                )
                commit_val = ev.get("commit_sha") or (
                    iss["commit_sha"] if (not has_snapshot and iss["status"] == "verified") else ""
                )
                detail = ev.get("verification_evidence") or (
                    iss["verification_evidence"] if (not has_snapshot and iss["status"] == "verified") else ""
                ) or ev["note"]
            else:
                vlevel = ev.get("verification_level", "")
                commit_val = ev.get("commit_sha", "")
                detail = ev["note"]
            vlevel_cell = f"`{vlevel}`" if vlevel else "-"
            commit_cell = md_escape_cell(md_inline_code(commit_val)) if commit_val else "-"
            status_cell = f"`{ev_status}` (reopened)" if ev.get("from_status") in disposition_statuses and ev_status in ACTIVE_STATUSES else f"`{ev_status}`"
            log_lines.append(
                f"| `{ts}` | {issue_wikilink(iss, in_table=True)} | {status_cell} | {vlevel_cell} | "
                f"{commit_cell} | {md_escape_cell(md_escape_prose_wikilinks(detail, valid_targets))} |"
            )
    log_lines.append("")

    return {
        "03_Tracker/_Index.md": "\n".join(index_lines),
        "03_Tracker/Resolution_Board.md": "\n".join(board_lines),
        "03_Tracker/Fix_Log.md": "\n".join(log_lines),
    }


def render_division_files(state: dict[str, Any], catalog: dict[str, Any]) -> dict[str, str]:
    metrics = compute_metrics(state)
    rules_by_div: dict[str, list[dict[str, Any]]] = {d: [] for d in catalog["divisions"]}
    for rule in catalog["rules"]:
        rules_by_div[rule["division"]].append(rule)

    issues_by_div: dict[str, list[dict[str, Any]]] = {d: [] for d in catalog["divisions"]}
    issues_by_rule: dict[str, list[dict[str, Any]]] = {}
    for iss in state["issues"]:
        issues_by_div[iss["division"]].append(iss)
        for r in iss["rules"]:
            issues_by_rule.setdefault(r, []).append(iss)

    files: dict[str, str] = {}

    idx_lines = [
        "---",
        "generated_by: ux-vault",
        "type: index",
        "section: divisions",
        f"updated_at: {yaml_quote(state['project']['updated_at'])}",
        "tags:",
        "  - ux-audit",
        "  - divisions",
        "---",
        "",
        "# Audit Divisions & Universal UX Constitution",
        "",
        "Back to [[00_Home|Home]] · [[00_Mindmap.canvas|Mindmap Canvas]] · [[02_Issues/_Index|Issues Catalog]]",
        "",
        "| Division | Rules | Active Issues | Verified | Total Issues |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for div_id in sorted(catalog["divisions"]):
        dstat = metrics["by_division"][div_id]
        idx_lines.append(
            f"| {division_wikilink(catalog, div_id, in_table=True)} | {len(rules_by_div[div_id])} | "
            f"{dstat['open']} | {dstat['verified']} | {dstat['total']} |"
        )
    idx_lines.append("")
    files["04_Rules_And_Divisions/_Index.md"] = "\n".join(idx_lines)

    for div_id in sorted(catalog["divisions"]):
        div = catalog["divisions"][div_id]
        div_issues = sorted(issues_by_div[div_id], key=issue_sort_key)
        lines = [
            "---",
            "generated_by: ux-vault",
            "type: division",
            f"division: {yaml_quote(div_id)}",
            f"name: {yaml_quote(div['name'])}",
            f"updated_at: {yaml_quote(state['project']['updated_at'])}",
            "tags:",
            "  - ux-audit",
            "  - division",
            f"  - division-{div_id.lower()}",
            "---",
            "",
            f"# {div_id}: {div['name']}",
            "",
            "Navigation: [[00_Home|Home]] · [[04_Rules_And_Divisions/_Index|All Divisions]] · [[00_Mindmap.canvas|Mindmap]]",
            "",
            f"> {div['focus']}",
            "",
            f"## Findings Owned by {div_id} ({len(div_issues)})",
            "",
        ]
        if div_issues:
            for iss in div_issues:
                lines.append(
                    f"- {issue_wikilink(iss, include_severity=True)} — "
                    f"`{iss['status']}` · `{iss['evidence_level']}` · "
                    f"{', '.join(f'`{r}`' for r in iss['rules'])}"
                )
        else:
            lines.append("_No findings recorded by this division yet._")

        lines.extend(
            [
                "",
                f"## Assigned Rules ({len(rules_by_div[div_id])})",
                "",
                "| Rule | Part | Strictness | Archetypes | Rule Title | Linked Issues |",
                "| --- | --- | --- | --- | --- | --- |",
            ]
        )
        for rule in rules_by_div[div_id]:
            r_issues = sorted(issues_by_rule.get(rule["id"], []), key=issue_sort_key)
            linked = ", ".join(issue_wikilink(i, in_table=True) for i in r_issues) if r_issues else "-"
            part_lbl = "Part I" if rule["part"] == "part1-product" else "Part II"
            lines.append(
                f"| `{rule['id']}` | {part_lbl} | `{rule['strictness']}` | "
                f"{md_escape_cell(', '.join(rule['archetypes']))} | "
                f"{md_escape_cell(rule['title'])} | {linked} |"
            )
        lines.append("")
        files[division_note_rel(catalog, div_id)] = "\n".join(lines)

    return files


def is_generated_markdown(path: Path) -> bool:
    try:
        head = path.read_text(encoding="utf-8")[:300]
    except OSError:
        return False
    return head.startswith("---\n") and "generated_by: ux-vault" in head


def build_expected_vault_files(state: dict[str, Any], catalog: dict[str, Any]) -> dict[str, str]:
    rule_map = {r["id"]: r for r in catalog["rules"]}
    expected: dict[str, str] = {}

    expected[".gitignore"] = INTERNAL_GITIGNORE
    for cfg_name, cfg_obj in build_obsidian_configs().items():
        expected[f".obsidian/{cfg_name}"] = (
            json.dumps(cfg_obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
        )

    expected["00_Home.md"] = render_home_md(state, catalog)
    expected["00_Mindmap.md"] = render_mindmap_md(state, catalog)
    expected["00_Mindmap.canvas"] = (
        json.dumps(render_mindmap_canvas(state, catalog), indent=2, sort_keys=True, ensure_ascii=False)
        + "\n"
    )

    expected["01_Inventory/_Index.md"] = render_inventory_index(state)
    for page in state["pages"]:
        expected[page_note_rel(page)] = render_page_note(page, state, catalog)

    expected["02_Issues/_Index.md"] = render_issues_index(state, catalog)
    for issue in state["issues"]:
        expected[issue_note_rel(issue)] = render_issue_note(issue, state, catalog, rule_map)

    expected.update(render_tracker_files(state, catalog))
    expected["03_Tracker/Coverage.md"] = render_coverage_md(state, catalog)
    expected.update(render_division_files(state, catalog))
    return expected


def ensure_authored_files(vault_root: Path, state: dict[str, Any]) -> list[str]:
    """Create the hand-authored documents if they are missing. Existing ones are never touched."""
    created: list[str] = []
    for rel_path, template_name in AUTHORED_FILES.items():
        target = vault_root / rel_path
        if target.exists():
            continue
        template = ASSETS_DIR / template_name
        if template.is_file():
            content = template.read_text(encoding="utf-8")
        else:  # skill installed without its assets
            content = f"# {Path(rel_path).stem} — {{{{project_name}}}}\n\nNot written yet.\n"
        atomic_write_text(target, content.replace("{{project_name}}", state["project"]["name"]))
        created.append(rel_path)
    (vault_root / "05_Design" / "screens").mkdir(parents=True, exist_ok=True)
    (vault_root / EVIDENCE_DIR).mkdir(parents=True, exist_ok=True)
    return created


def sync_vault(vault_root: Path, state: dict[str, Any], catalog: dict[str, Any]) -> dict[str, int]:
    (vault_root / ".cache").mkdir(parents=True, exist_ok=True)
    ensure_authored_files(vault_root, state)
    expected = build_expected_vault_files(state, catalog)
    written = 0
    unchanged = 0
    removed = 0

    for rel_path, content in sorted(expected.items()):
        target = vault_root / rel_path
        if target.is_file():
            existing = target.read_text(encoding="utf-8")
            if existing == content:
                unchanged += 1
                continue
        atomic_write_text(target, content)
        written += 1

    # Remove stale generated markdown files inside managed note dirs only
    expected_set = set(expected.keys())
    for subdir in MANAGED_NOTE_DIRS:
        dir_path = vault_root / subdir
        if not dir_path.is_dir():
            continue
        for md_file in sorted(dir_path.glob("*.md")):
            rel = md_file.relative_to(vault_root).as_posix()
            if rel not in expected_set and is_generated_markdown(md_file):
                md_file.unlink()
                removed += 1

    return {"written": written, "unchanged": unchanged, "removed": removed}


def validate_vault(vault_root: Path, catalog: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    try:
        state = load_state(vault_root)
    except VaultError as exc:
        return {"ok": False, "errors": [str(exc)], "warnings": []}

    rule_map = {r["id"]: r for r in catalog["rules"]}
    valid_archetypes = set(catalog["archetypes"])
    if state.get("schema_version") != SCHEMA_VERSION:
        errors.append(
            f"Unsupported schema_version '{state.get('schema_version')}' (expected '{SCHEMA_VERSION}')."
        )

    page_ids: set[str] = set()
    for p in state.get("pages", []):
        pid = p.get("id", "")
        if not re.fullmatch(r"PG-\d{3,}", pid):
            errors.append(f"Invalid page ID: '{pid}'")
        if pid in page_ids:
            errors.append(f"Duplicate page ID in state: '{pid}'")
        page_ids.add(pid)
        if not str(p.get("name", "")).strip():
            errors.append(f"Page {pid} has empty name")
        if not str(p.get("route", "")).strip():
            errors.append(f"Page {pid} has empty route")
        p_arch = p.get("archetypes", [])
        if not isinstance(p_arch, list) or not p_arch:
            errors.append(f"Page {pid} must declare at least one archetype")
        else:
            bad_arch = [a for a in p_arch if a not in valid_archetypes]
            if bad_arch:
                errors.append(f"Page {pid} has invalid archetypes {bad_arch}")
        if p.get("frequency") not in FREQUENCIES:
            errors.append(f"Page {pid} has invalid frequency '{p.get('frequency')}'")
        if p.get("environment") not in ENVIRONMENTS:
            errors.append(f"Page {pid} has invalid environment '{p.get('environment')}'")
        if p.get("evidence_level") not in EVIDENCE_LEVELS:
            errors.append(f"Page {pid} has invalid evidence_level '{p.get('evidence_level')}'")

    issue_ids: set[str] = set()
    for iss in state.get("issues", []):
        iid = iss.get("id", "")
        if not re.fullmatch(r"ISS-\d{3,}", iid):
            errors.append(f"Invalid issue ID: '{iid}'")
        if iid in issue_ids:
            errors.append(f"Duplicate issue ID in state: '{iid}'")
        issue_ids.add(iid)

    for iss in state.get("issues", []):
        iid = iss.get("id", "<unknown>")
        if not str(iss.get("title", "")).strip():
            errors.append(f"Issue {iid} has empty title")
        if not str(iss.get("evidence_detail", "")).strip():
            errors.append(f"Issue {iid} has empty evidence_detail")
        if not str(iss.get("summary", "")).strip():
            errors.append(f"Issue {iid} has empty summary")
        if not str(iss.get("recommendation", "")).strip():
            errors.append(f"Issue {iid} has empty recommendation")
        if iss.get("page_id") != "GLOBAL" and iss.get("page_id") not in page_ids:
            errors.append(f"Issue {iid} references missing page_id '{iss.get('page_id')}'")
        if iss.get("division") not in catalog["divisions"]:
            errors.append(f"Issue {iid} has invalid division '{iss.get('division')}'")
        if iss.get("severity") not in SEVERITIES:
            errors.append(f"Issue {iid} has invalid severity '{iss.get('severity')}'")
        if iss.get("status") not in STATUSES:
            errors.append(f"Issue {iid} has invalid status '{iss.get('status')}'")
        if iss.get("evidence_level") not in EVIDENCE_LEVELS:
            errors.append(f"Issue {iid} has invalid evidence_level '{iss.get('evidence_level')}'")
        if iss.get("part") not in PARTS:
            errors.append(f"Issue {iid} has invalid part '{iss.get('part')}'")
        rules = iss.get("rules", [])
        if not rules:
            errors.append(f"Issue {iid} has no cited rules")
        known_cited: list[str] = []
        for r in rules:
            if r not in rule_map:
                errors.append(f"Issue {iid} cites unknown rule '{r}'")
            else:
                known_cited.append(r)
                if rule_map[r]["part"] != iss.get("part"):
                    errors.append(
                        f"Issue {iid} part '{iss.get('part')}' mismatches rule {r} part '{rule_map[r]['part']}'"
                    )
        if known_cited and iss.get("division") in catalog["divisions"]:
            owning_divisions = {rule_map[r]["division"] for r in known_cited}
            if iss["division"] not in owning_divisions:
                errors.append(
                    f"Issue {iid} division '{iss['division']}' does not own any cited rule in {known_cited} "
                    f"(owned by {', '.join(sorted(owning_divisions))})"
                )
        if iss.get("part") == "part2-governance" and iss.get("division") != "D5":
            errors.append(f"Governance issue {iid} must belong to D5, not '{iss.get('division')}'")
        vlevel = str(iss.get("verification_level", "")).strip()
        if vlevel and vlevel not in EVIDENCE_LEVELS:
            errors.append(f"Issue {iid} has invalid verification_level '{vlevel}'")
        if iss.get("status") == "verified":
            if not str(iss.get("verification_evidence", "")).strip():
                errors.append(f"Verified issue {iid} is missing verification_evidence")
            if not vlevel:
                errors.append(f"Verified issue {iid} is missing verification_level")
        for rel in iss.get("related_issues", []):
            if rel not in issue_ids:
                errors.append(f"Issue {iid} references missing related issue '{rel}'")
            elif rel == iid:
                errors.append(f"Issue {iid} references itself in related_issues")

    if not errors:
        vault_root_resolved = vault_root.resolve()
        expected = build_expected_vault_files(state, catalog)
        for rel_path, expected_content in sorted(expected.items()):
            actual_path = vault_root / rel_path
            if not actual_path.is_file():
                errors.append(f"Missing generated vault file: {rel_path} (run `ux_vault.py sync`)")
                continue
            if actual_path.read_text(encoding="utf-8") != expected_content:
                warnings.append(f"Out-of-sync vault file: {rel_path} (run `ux_vault.py sync`)")

        for rel_path in AUTHORED_FILES:
            if not (vault_root / rel_path).is_file():
                errors.append(f"Missing project document: {rel_path} (run `ux_vault.py sync` to scaffold it)")

        # Validate Canvas JSON structure, geometry & non-overlapping nodes
        canvas_path = vault_root / "00_Mindmap.canvas"
        if canvas_path.is_file():
            try:
                canvas = json.loads(canvas_path.read_text(encoding="utf-8"))
                node_ids: set[str] = set()
                non_group_nodes: list[dict[str, Any]] = []
                for node in canvas.get("nodes", []):
                    nid = node.get("id")
                    if not nid or nid in node_ids:
                        errors.append(f"Canvas has missing or duplicate node id: {nid}")
                    else:
                        node_ids.add(nid)
                    geom_ok = all(
                        isinstance(node.get(k), (int, float)) for k in ("x", "y", "width", "height")
                    ) and node.get("width", 0) > 0 and node.get("height", 0) > 0
                    if not geom_ok:
                        errors.append(f"Canvas node '{nid}' has invalid geometry (x/y/width/height)")
                    elif node.get("type") != "group":
                        non_group_nodes.append(node)
                    if node.get("type") == "file":
                        rel_file = str(node.get("file", ""))
                        fpath = (vault_root / rel_file).resolve()
                        if not fpath.is_relative_to(vault_root_resolved) or not fpath.is_file():
                            errors.append(f"Canvas file node '{nid}' points to missing or out-of-vault file '{rel_file}'")
                for idx, a in enumerate(non_group_nodes):
                    for b in non_group_nodes[idx + 1 :]:
                        overlap_x = a["x"] < b["x"] + b["width"] and b["x"] < a["x"] + a["width"]
                        overlap_y = a["y"] < b["y"] + b["height"] and b["y"] < a["y"] + a["height"]
                        if overlap_x and overlap_y:
                            errors.append(f"Canvas nodes overlap: '{a['id']}' and '{b['id']}'")
                edge_ids: set[str] = set()
                for edge in canvas.get("edges", []):
                    eid = edge.get("id")
                    if not eid or eid in edge_ids:
                        errors.append(f"Canvas has missing or duplicate edge id: {eid}")
                    else:
                        edge_ids.add(eid)
                    if edge.get("fromNode") not in node_ids:
                        errors.append(f"Canvas edge '{eid}' has missing fromNode '{edge.get('fromNode')}'")
                    if edge.get("toNode") not in node_ids:
                        errors.append(f"Canvas edge '{eid}' has missing toNode '{edge.get('toNode')}'")
            except json.JSONDecodeError as exc:
                errors.append(f"Invalid JSON in 00_Mindmap.canvas: {exc}")

        # Validate every [[Wikilink]] in every Markdown file inside `.ui_audit`
        wikilink_re = re.compile(r"(?<!\\)\[\[([^\]|#\\]+)(?:#[^\]|\\]+)?(?:\\?\|[^\]]+)?\]\]")
        for md_file in sorted(vault_root.rglob("*.md")):
            if ".cache" in md_file.parts:
                continue
            content = md_file.read_text(encoding="utf-8")
            stripped = strip_non_link_markdown(content)
            for match in wikilink_re.finditer(stripped):
                target = match.group(1).strip()
                if not target:
                    continue
                candidates = [
                    (vault_root / target).resolve(),
                    (vault_root / f"{target}.md").resolve(),
                ]
                valid = any(c.is_relative_to(vault_root_resolved) and c.is_file() for c in candidates)
                if not valid:
                    rel_src = md_file.relative_to(vault_root).as_posix()
                    errors.append(f"Broken wikilink `[[{target}]]` in {rel_src}")

    return {
        "ok": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "pages": len(state.get("pages", [])),
        "issues": len(state.get("issues", [])),
    }


def append_repo_gitignore(repo_path: Path) -> bool:
    gi_path = repo_path / ".gitignore"
    entry = f"{VAULT_DIR_NAME}/"
    existing_lines: list[str] = []
    if gi_path.is_file():
        existing_text = gi_path.read_text(encoding="utf-8")
        existing_lines = [line.strip() for line in existing_text.splitlines()]
        if entry in existing_lines or VAULT_DIR_NAME in existing_lines:
            return False
        prefix = existing_text if (not existing_text or existing_text.endswith("\n")) else existing_text + "\n"
    else:
        prefix = ""
    new_text = f"{prefix}{entry}\n"
    atomic_write_text(gi_path, new_text)
    return True


def emit(data: Any, as_json: bool, text: str) -> None:
    if as_json:
        print(json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False))
    else:
        print(text)


# --- Command handlers ---


def cmd_init(args: argparse.Namespace, catalog: dict[str, Any]) -> None:
    repo_path = Path(args.repo).expanduser().resolve()
    vault_root = vault_root_for(args.repo)
    state_path = vault_root / STATE_REL_PATH

    with vault_lock(vault_root):
        if state_path.is_file() and not args.force and not args.update:
            raise VaultError(
                f"Vault already exists at {vault_root}. Pass --update to update metadata or --force to reinitialize."
            )
        now = utc_now()
        if state_path.is_file() and args.update and not args.force:
            state = load_state(vault_root)
            if args.project_name is not None:
                proj_name = normalize_single_line(args.project_name)
                if not proj_name:
                    raise VaultError("Project name cannot be empty.")
                state["project"]["name"] = proj_name
            if args.stack is not None:
                state["project"]["stack"] = normalize_single_line(args.stack)
            if args.language is not None:
                lang = normalize_single_line(args.language)
                if not lang:
                    raise VaultError("Working language cannot be empty.")
                state["project"]["working_language"] = lang
            state["project"]["updated_at"] = now
        else:
            project_name = normalize_single_line(args.project_name or repo_path.name)
            if not project_name:
                raise VaultError("Project name cannot be empty.")
            state = {
                "schema_version": SCHEMA_VERSION,
                "project": {
                    "name": project_name,
                    "stack": normalize_single_line(args.stack or ""),
                    "working_language": normalize_single_line(args.language or "en") or "en",
                    "created_at": now,
                    "updated_at": now,
                },
                "counters": {"page": 0, "issue": 0},
                "pages": [],
                "issues": [],
            }
        save_state(vault_root, state)
        sync_stats = sync_vault(vault_root, state, catalog)

    gitignore_updated = False
    if args.gitignore:
        gitignore_updated = append_repo_gitignore(repo_path)

    payload = {
        "vault": str(vault_root),
        "project": state["project"],
        "sync": sync_stats,
        "repo_gitignore_updated": gitignore_updated,
    }
    msg = (
        f"Initialized UX Audit Obsidian Vault at {vault_root}\n"
        f"Project: {state['project']['name']} | Written: {sync_stats['written']} files"
        + (" | Added `.ui_audit/` to repo .gitignore" if gitignore_updated else "")
    )
    emit(payload, args.json, msg)


def cmd_status(args: argparse.Namespace, catalog: dict[str, Any]) -> None:
    vault_root = vault_root_for(args.repo)
    state = load_state(vault_root)
    metrics = compute_metrics(state)
    gaps = coverage_gaps(state, catalog)
    payload = {
        "vault": str(vault_root),
        "project": state["project"],
        "metrics": metrics,
        "coverage_gaps": gaps,
    }
    p1 = metrics["by_part"]["part1-product"]
    p2 = metrics["by_part"]["part2-governance"]
    lines = [
        f"Vault: {vault_root}",
        f"Project: {state['project']['name']} ({state['project'].get('stack') or 'stack unspecified'})",
        f"Pages: {metrics['pages_total']} | Total Issues: {metrics['issues_total']}",
        (
            f"Part I  (Product UX): active={p1['open'] + p1['in_progress']} "
            f"(P0:{p1['open_by_severity']['P0']} P1:{p1['open_by_severity']['P1']} "
            f"P2:{p1['open_by_severity']['P2']} P3:{p1['open_by_severity']['P3']}) | verified={p1['verified']}"
        ),
        (
            f"Part II (Governance): active={p2['open'] + p2['in_progress']} "
            f"(P0:{p2['open_by_severity']['P0']} P1:{p2['open_by_severity']['P1']} "
            f"P2:{p2['open_by_severity']['P2']} P3:{p2['open_by_severity']['P3']}) | verified={p2['verified']}"
        ),
        (
            f"Evidence: live-verified={metrics['by_evidence']['live-verified']} "
            f"visual-only={metrics['by_evidence']['visual-only']} "
            f"static-code={metrics['by_evidence']['static-code']}"
        ),
        f"Coverage: {len(gaps)} page/division pairs not yet examined",
    ]
    emit(payload, args.json, "\n".join(lines))


def cmd_rules_list(args: argparse.Namespace, catalog: dict[str, Any]) -> None:
    rules = list(catalog["rules"])
    if args.division:
        div = args.division.strip().upper()
        if div not in catalog["divisions"]:
            raise VaultError(f"Unknown division '{div}'. Allowed: {', '.join(sorted(catalog['divisions']))}")
        rules = [r for r in rules if r["division"] == div]
    if args.part:
        part = args.part.strip().lower()
        if part not in PARTS:
            raise VaultError(f"Unknown part '{part}'. Allowed: {', '.join(PARTS)}")
        rules = [r for r in rules if r["part"] == part]
    if args.strictness:
        strict = args.strictness.strip().lower()
        if strict not in ("must", "contextual"):
            raise VaultError("Strictness must be 'Must' or 'Contextual'.")
        rules = [r for r in rules if r["strictness"].lower() == strict]
    if args.archetype:
        arch = args.archetype.strip()
        if arch not in catalog["archetypes"]:
            raise VaultError(f"Unknown archetype '{arch}'. Allowed: {', '.join(catalog['archetypes'])}")
        if arch == "Governance":
            rules = [r for r in rules if "Governance" in r["archetypes"]]
        else:
            rules = [r for r in rules if "All" in r["archetypes"] or arch in r["archetypes"]]

    if args.evidence:
        need = args.evidence.strip().lower()
        if need not in EVIDENCE_NEEDS:
            raise VaultError(f"Unknown evidence need '{need}'. Allowed: {', '.join(EVIDENCE_NEEDS)}")
        rules = [r for r in rules if r.get("evidence") == need]

    text_lines = [f"Matched {len(rules)} rules:"]
    for r in rules:
        text_lines.append(
            f"- {r['id']} [{r['division']}] [{r['strictness']}] ({', '.join(r['archetypes'])}) "
            f"[evidence: {r.get('evidence', 'code')}] {r['title']}"
        )
        if args.full:
            text_lines.extend(rule_text_lines(r, indent="    "))
    emit({"count": len(rules), "rules": rules}, args.json, "\n".join(text_lines))


def rule_text_lines(rule: dict[str, Any], indent: str = "") -> list[str]:
    lines = []
    if rule.get("statement"):
        lines.append(f"{indent}Rule: {rule['statement']}")
    if rule.get("why"):
        lines.append(f"{indent}Why: {rule['why']}")
    if rule.get("example"):
        lines.append(f"{indent}Example: {rule['example']}")
    if rule.get("source"):
        lines.append(f"{indent}Source: {rule['source']}")
    return lines


def cmd_rules_add(args: argparse.Namespace, catalog: dict[str, Any]) -> None:
    """Register a project-specific rule so findings can cite it."""
    vault_root = vault_root_for(args.repo)
    rule_id = args.id.strip().upper()
    if not PROJECT_RULE_RE.fullmatch(rule_id):
        raise VaultError(f"Invalid project rule ID '{rule_id}'. Expected format PRJ-001.")
    division = args.division.strip().upper()
    if division not in catalog["divisions"]:
        raise VaultError(f"Unknown division '{division}'. Allowed: {', '.join(sorted(catalog['divisions']))}")
    part = (args.part or "part1-product").strip().lower()
    if part not in PARTS:
        raise VaultError(f"Unknown part '{part}'. Allowed: {', '.join(PARTS)}")
    if part == "part2-governance" and division != "D5":
        raise VaultError("Governance rules belong to division D5.")
    strictness = (args.strictness or "Must").strip().capitalize()
    if strictness not in ("Must", "Contextual"):
        raise VaultError("Strictness must be 'Must' or 'Contextual'.")
    severity = (args.severity or "P2").strip().upper()
    if severity not in SEVERITIES:
        raise VaultError(f"Invalid severity '{severity}'. Allowed: {', '.join(SEVERITIES)}")
    evidence = (args.evidence or "code").strip().lower()
    if evidence not in EVIDENCE_NEEDS:
        raise VaultError(f"Unknown evidence need '{evidence}'. Allowed: {', '.join(EVIDENCE_NEEDS)}")
    archetypes = parse_csv_list(args.archetypes) or (["Governance"] if part == "part2-governance" else ["All"])
    bad_arch = [a for a in archetypes if a not in catalog["archetypes"]]
    if bad_arch:
        raise VaultError(f"Unknown archetypes {bad_arch}. Allowed: {', '.join(catalog['archetypes'])}")
    title = normalize_single_line(args.title)
    statement = normalize_single_line(args.statement)
    why = normalize_single_line(args.why)
    if not title or not statement or not why:
        raise VaultError("A project rule needs a non-empty --title, --statement and --why.")
    rule = {
        "id": rule_id,
        "part": part,
        "division": division,
        "category": "Project Rules",
        "strictness": strictness,
        "archetypes": archetypes,
        "default_severity": severity,
        "evidence": evidence,
        "title": title,
        "statement": statement,
        "why": why,
        "source": normalize_single_line(args.source or "PROJECT.md"),
    }
    with vault_lock(vault_root):
        state = load_state(vault_root)
        existing = state.setdefault("project_rules", [])
        if any(r["id"] == rule_id for r in existing):
            if not args.update:
                raise VaultError(f"Project rule '{rule_id}' already exists. Pass --update to replace it.")
            existing[:] = [r for r in existing if r["id"] != rule_id]
        existing.append(rule)
        existing.sort(key=lambda r: id_sort_key(r["id"]))
        state["project"]["updated_at"] = utc_now()
        save_state(vault_root, state)
        merged = dict(catalog)
        merged["rules"] = [r for r in catalog["rules"] if r["id"] != rule_id] + [rule]
        sync_vault(vault_root, state, merged)
    emit(rule, args.json, f"Registered project rule {rule_id} [{division}] {title}")


def cmd_rules_show(args: argparse.Namespace, catalog: dict[str, Any]) -> None:
    rid = args.rule_id.strip().upper()
    rule_map = {r["id"]: r for r in catalog["rules"]}
    if rid not in rule_map:
        raise VaultError(f"Unknown rule ID '{rid}'.")
    r = rule_map[rid]
    div = catalog["divisions"][r["division"]]
    payload = {"rule": r, "division_info": div}
    text = "\n".join(
        [
            f"{r['id']} — {r['title']}",
            f"Part: {r['part']} | Division: {r['division']} ({div['name']})",
            f"Category: {r['category']}",
            f"Strictness: {r['strictness']} | Default Severity: {r['default_severity']} | "
            f"Evidence needed: {r.get('evidence', 'code')}",
            f"Archetypes: {', '.join(r['archetypes'])}",
            *rule_text_lines(r),
        ]
    )
    emit(payload, args.json, text)


def cmd_page_add(args: argparse.Namespace, catalog: dict[str, Any]) -> None:
    vault_root = vault_root_for(args.repo)
    with vault_lock(vault_root):
        state = load_state(vault_root)
        by_id = {p["id"]: p for p in state["pages"]}
        existing_ids = set(by_id.keys())
        explicit_id = (args.id or "").strip().upper()
        existing_page = by_id.get(explicit_id) if explicit_id else None
        raw: dict[str, Any] = {
            "id": explicit_id,
            "name": args.name,
            "route": args.route,
            "archetypes": parse_csv_list(args.archetypes) if args.archetypes is not None else None,
            "frequency": args.frequency,
            "environment": args.environment,
            "source_files": parse_csv_list(args.files) if args.files is not None else None,
            "states": parse_csv_list(args.states) if args.states is not None else None,
            "evidence_level": args.evidence,
            "notes": args.notes,
        }
        page, is_update = validate_page_payload(
            raw,
            catalog,
            existing_ids,
            state,
            allow_update=bool(args.update),
            existing_page=existing_page,
        )
        if is_update:
            state["pages"] = [page if p["id"] == page["id"] else p for p in state["pages"]]
        else:
            state["pages"].append(page)
        state["project"]["updated_at"] = page["updated_at"]
        save_state(vault_root, state)
        if not args.no_sync:
            sync_vault(vault_root, state, catalog)

    emit(page, args.json, f"{'Updated' if is_update else 'Added'} page {page['id']}: {page['name']} ({page['route']})")


def cmd_page_import(args: argparse.Namespace, catalog: dict[str, Any]) -> None:
    vault_root = vault_root_for(args.repo)
    src_path = Path(args.file).expanduser().resolve()
    if not src_path.is_file():
        raise VaultError(f"Import file not found: {src_path}", exit_code=2)
    try:
        raw_data = json.loads(src_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise VaultError(f"Invalid JSON in {src_path}: {exc}", exit_code=2) from exc

    items = raw_data.get("pages") if isinstance(raw_data, dict) else raw_data
    if not isinstance(items, list):
        raise VaultError("Page import JSON must be a list or an object with a `pages` list.", exit_code=2)

    added: list[str] = []
    updated: list[str] = []
    skipped: list[str] = []

    with vault_lock(vault_root):
        state = load_state(vault_root)
        by_route = {normalize_single_line(p["route"]).lower(): p for p in state["pages"]}
        by_id = {p["id"]: p for p in state["pages"]}
        existing_ids = set(by_id.keys())

        for item in items:
            if not isinstance(item, dict):
                raise VaultError("Each page entry in import JSON must be an object.", exit_code=2)
            cand_id = str(item.get("id", "")).strip().upper()
            route_key = normalize_single_line(str(item.get("route", ""))).lower()
            if args.dedupe and not args.update:
                if cand_id and cand_id in existing_ids:
                    skipped.append(cand_id)
                    continue
                if not cand_id and route_key in by_route:
                    skipped.append(by_route[route_key]["id"])
                    continue
            elif args.dedupe and not cand_id and route_key in by_route:
                skipped.append(by_route[route_key]["id"])
                continue

            existing_page = by_id.get(cand_id) if cand_id else None
            page, is_update = validate_page_payload(
                item,
                catalog,
                existing_ids,
                state,
                allow_update=bool(args.update),
                existing_page=existing_page,
            )
            if is_update:
                old_route = normalize_single_line(by_id[page["id"]]["route"]).lower()
                if old_route in by_route and by_route[old_route]["id"] == page["id"]:
                    del by_route[old_route]
                state["pages"] = [page if p["id"] == page["id"] else p for p in state["pages"]]
                updated.append(page["id"])
            else:
                state["pages"].append(page)
                existing_ids.add(page["id"])
                added.append(page["id"])
            by_id[page["id"]] = page
            by_route[normalize_single_line(page["route"]).lower()] = page

        if added or updated:
            state["project"]["updated_at"] = utc_now()
            save_state(vault_root, state)
            if not args.no_sync:
                sync_vault(vault_root, state, catalog)

    payload = {"added": added, "updated": updated, "skipped": skipped}
    emit(
        payload,
        args.json,
        f"Page import complete — added: {len(added)}, updated: {len(updated)}, skipped: {len(skipped)}",
    )


def cmd_page_list(args: argparse.Namespace, catalog: dict[str, Any]) -> None:
    vault_root = vault_root_for(args.repo)
    state = load_state(vault_root)
    pages = list(state["pages"])
    if args.archetype:
        arch = args.archetype.strip()
        if arch not in catalog["archetypes"]:
            raise VaultError(f"Unknown archetype '{arch}'. Allowed: {', '.join(catalog['archetypes'])}")
        pages = [p for p in pages if arch in p["archetypes"]]
    lines = [f"Pages ({len(pages)}):"]
    for p in pages:
        lines.append(
            f"- {p['id']} | {p['name']} ({p['route']}) | [{', '.join(p['archetypes'])}] | {p['evidence_level']}"
        )
    emit({"count": len(pages), "pages": pages}, args.json, "\n".join(lines))


def cmd_issue_add(args: argparse.Namespace, catalog: dict[str, Any]) -> None:
    vault_root = vault_root_for(args.repo)
    rule_map = {r["id"]: r for r in catalog["rules"]}

    with vault_lock(vault_root):
        state = load_state(vault_root)
        page_ids = {p["id"] for p in state["pages"]}
        existing_issue_ids = {i["id"] for i in state["issues"]}
        raw = {
            "id": args.id or "",
            "page_id": args.page,
            "division": args.division,
            "severity": args.severity,
            "status": args.status,
            "part": args.part,
            "title": args.title,
            "rules": parse_csv_list(args.rules),
            "evidence_level": args.evidence,
            "evidence_detail": args.evidence_detail,
            "source_files": parse_csv_list(args.files),
            "summary": args.summary,
            "recommendation": args.recommendation,
            "related_issues": parse_csv_list(args.related),
            "verification_evidence": args.verification_evidence or "",
            "verification_level": args.verification_level or "",
            "commit_sha": args.commit or "",
            "files_changed": parse_csv_list(args.files_changed),
            "screenshots": parse_csv_list(args.screenshots),
        }
        issue = validate_issue_payload(
            raw, catalog, rule_map, page_ids, existing_issue_ids, state, vault_root=vault_root
        )
        state["issues"].append(issue)
        state["project"]["updated_at"] = issue["updated_at"]
        save_state(vault_root, state)
        if not args.no_sync:
            sync_vault(vault_root, state, catalog)

    emit(
        issue,
        args.json,
        f"Added issue {issue['id']} [{issue['severity']}] ({issue['division']}, {issue['part']}): {issue['title']}",
    )


def cmd_issue_import(args: argparse.Namespace, catalog: dict[str, Any]) -> None:
    vault_root = vault_root_for(args.repo)
    src_path = Path(args.file).expanduser().resolve()
    if not src_path.is_file():
        raise VaultError(f"Import file not found: {src_path}", exit_code=2)
    try:
        raw_data = json.loads(src_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise VaultError(f"Invalid JSON in {src_path}: {exc}", exit_code=2) from exc

    wrapper_division = ""
    raw_coverage: list[Any] = []
    if isinstance(raw_data, dict):
        items = raw_data.get("issues", [] if "coverage" in raw_data else None)
        raw_coverage = raw_data.get("coverage") or []
        if not isinstance(raw_coverage, list):
            raise VaultError("`coverage` must be a list.", exit_code=2)
        if raw_data.get("division") is not None:
            wrapper_division = str(raw_data.get("division", "")).strip().upper()
            if wrapper_division and wrapper_division not in catalog["divisions"]:
                raise VaultError(
                    f"Invalid wrapper division '{wrapper_division}' in {src_path}. "
                    f"Allowed: {', '.join(sorted(catalog['divisions']))}"
                )
    else:
        items = raw_data

    if not isinstance(items, list):
        raise VaultError("Issue import JSON must be a list or an object with an `issues` list.", exit_code=2)

    rule_map = {r["id"]: r for r in catalog["rules"]}
    added: list[str] = []
    skipped: list[str] = []

    with vault_lock(vault_root):
        state = load_state(vault_root)
        page_ids = {p["id"] for p in state["pages"]}
        existing_issue_ids = {i["id"] for i in state["issues"]}
        existing_keys = {issue_dedupe_key(i): i["id"] for i in state["issues"]}
        batch_explicit_ids = {
            str(it.get("id", "")).strip().upper()
            for it in items
            if isinstance(it, dict) and str(it.get("id", "")).strip()
        }

        staged_issues: list[dict[str, Any]] = []
        staged_ids = set(existing_issue_ids)
        staged_keys = dict(existing_keys)
        skipped_explicit_to_existing: dict[str, str] = {}

        for item in items:
            if not isinstance(item, dict):
                raise VaultError("Each issue entry in import JSON must be an object.", exit_code=2)

            effective_item = dict(item)
            item_div = str(effective_item.get("division", "")).strip().upper()
            if not item_div and wrapper_division:
                effective_item["division"] = wrapper_division
                item_div = wrapper_division
            elif item_div and wrapper_division and item_div != wrapper_division:
                raise VaultError(
                    f"Issue '{effective_item.get('title', '<untitled>')}' declares division '{item_div}' "
                    f"which conflicts with wrapper division '{wrapper_division}'."
                )

            # Check dedupe before counter allocation
            if args.dedupe:
                cand_page = str(effective_item.get("page_id") or effective_item.get("page") or "").strip().upper()
                cand_rules = tuple(sorted(r.upper() for r in normalize_list(effective_item.get("rules"))))
                cand_title = normalize_single_line(str(effective_item.get("title", ""))).lower()
                cand_key = (cand_page, item_div, cand_rules, cand_title)
                cand_id = str(effective_item.get("id", "")).strip().upper()
                if cand_key in staged_keys:
                    matched_id = staged_keys[cand_key]
                    if cand_id and cand_id != matched_id:
                        skipped_explicit_to_existing[cand_id] = matched_id
                    skipped.append(matched_id)
                    continue
                if cand_id and cand_id in staged_ids:
                    skipped.append(cand_id)
                    continue

            issue = validate_issue_payload(
                effective_item,
                catalog,
                rule_map,
                page_ids,
                staged_ids,
                state,
                pending_batch_ids=batch_explicit_ids,
                vault_root=vault_root,
            )
            staged_issues.append(issue)
            staged_ids.add(issue["id"])
            staged_keys[issue_dedupe_key(issue)] = issue["id"]
            added.append(issue["id"])

        # Post-stage integrity check: every related_issue must exist in final staged_ids (never dangling after dedupe)
        for iss in staged_issues:
            for rel in iss["related_issues"]:
                if rel not in staged_ids:
                    extra = (
                        f" (skipped as duplicate of {skipped_explicit_to_existing[rel]})"
                        if rel in skipped_explicit_to_existing
                        else ""
                    )
                    raise VaultError(
                        f"Issue '{iss['id']}' references related issue '{rel}' which was not added{extra}."
                    )

        staged_coverage = [
            validate_coverage_entry(c, catalog, rule_map, page_ids, wrapper_division) for c in raw_coverage
        ]
        if staged_issues or staged_coverage:
            state["issues"].extend(staged_issues)
            if staged_coverage:
                replaced = {(c["page_id"], c["division"]) for c in staged_coverage}
                kept = [
                    c for c in state.get("coverage", []) if (c["page_id"], c["division"]) not in replaced
                ]
                state["coverage"] = sorted(
                    kept + staged_coverage, key=lambda c: (id_sort_key(c["page_id"]), c["division"])
                )
            state["project"]["updated_at"] = utc_now()
            save_state(vault_root, state)
            if not args.no_sync:
                sync_vault(vault_root, state, catalog)

    payload = {"added": added, "skipped": skipped, "coverage_recorded": len(staged_coverage)}
    emit(
        payload,
        args.json,
        f"Issue import complete — added: {len(added)}{' (' + ', '.join(added) + ')' if added else ''}, "
        f"skipped: {len(skipped)}, coverage records: {len(staged_coverage)}",
    )


def filter_issues(
    issues: list[dict[str, Any]],
    args: argparse.Namespace,
    catalog: dict[str, Any],
) -> list[dict[str, Any]]:
    filtered = list(issues)
    if getattr(args, "status", None):
        allowed = {s.strip().lower() for s in args.status.split(",") if s.strip()}
        bad = allowed - set(STATUSES)
        if bad:
            raise VaultError(f"Invalid status filter {sorted(bad)}. Allowed: {', '.join(STATUSES)}")
        filtered = [i for i in filtered if i["status"] in allowed]
    if getattr(args, "severity", None):
        allowed = {s.strip().upper() for s in args.severity.split(",") if s.strip()}
        bad = allowed - set(SEVERITIES)
        if bad:
            raise VaultError(f"Invalid severity filter {sorted(bad)}. Allowed: {', '.join(SEVERITIES)}")
        filtered = [i for i in filtered if i["severity"] in allowed]
    if getattr(args, "max_severity", None):
        m = args.max_severity.strip().upper()
        if m not in SEVERITY_ORDER:
            raise VaultError(f"Invalid max-severity '{m}'. Allowed: {', '.join(SEVERITIES)}")
        filtered = [i for i in filtered if SEVERITY_ORDER[i["severity"]] <= SEVERITY_ORDER[m]]
    if getattr(args, "division", None):
        allowed_divs = {d.strip().upper() for d in args.division.split(",") if d.strip()}
        bad_divs = allowed_divs - set(catalog["divisions"].keys())
        if bad_divs:
            raise VaultError(
                f"Invalid division filter {sorted(bad_divs)}. Allowed: {', '.join(sorted(catalog['divisions']))}"
            )
        filtered = [i for i in filtered if i["division"] in allowed_divs]
    if getattr(args, "part", None):
        p = args.part.strip().lower()
        if p not in PARTS:
            raise VaultError(f"Invalid part '{p}'. Allowed: {', '.join(PARTS)}")
        filtered = [i for i in filtered if i["part"] == p]
    if getattr(args, "page", None):
        allowed_pages = {pg.strip().upper() for pg in args.page.split(",") if pg.strip()}
        filtered = [i for i in filtered if i["page_id"] in allowed_pages]
    return sorted(filtered, key=issue_sort_key)


def cmd_issue_list(args: argparse.Namespace, catalog: dict[str, Any]) -> None:
    vault_root = vault_root_for(args.repo)
    state = load_state(vault_root)
    filtered = filter_issues(state["issues"], args, catalog)
    lines = [f"Issues ({len(filtered)}):"]
    for i in filtered:
        lines.append(
            f"- {i['id']} [{i['severity']}] [{i['status']}] ({i['division']}, {i['page_id']}, {i['part']}) {i['title']}"
        )
    emit({"count": len(filtered), "issues": filtered}, args.json, "\n".join(lines))


def cmd_issue_next(args: argparse.Namespace, catalog: dict[str, Any]) -> None:
    vault_root = vault_root_for(args.repo)
    state = load_state(vault_root)
    active = [i for i in state["issues"] if i["status"] in ACTIVE_STATUSES]
    filtered = filter_issues(active, args, catalog)
    if not filtered:
        emit({"next": None, "remaining": 0}, args.json, "No actionable issues remaining.")
        return
    nxt = filtered[0]
    payload = {"next": nxt, "remaining": len(filtered), "note_path": issue_note_rel(nxt)}
    text = (
        f"Next issue ({len(filtered)} remaining): {nxt['id']} [{nxt['severity']}] [{nxt['status']}]\n"
        f"Title: {nxt['title']}\n"
        f"Scope: {nxt['page_id']} | Division: {nxt['division']} | Part: {nxt['part']} | Rules: {', '.join(nxt['rules'])}\n"
        f"Note: .ui_audit/{issue_note_rel(nxt)}"
    )
    emit(payload, args.json, text)


def cmd_issue_update(args: argparse.Namespace, catalog: dict[str, Any]) -> None:
    vault_root = vault_root_for(args.repo)
    issue_id = args.id.strip().upper()

    has_mutation = any(
        bool(v)
        for v in (
            args.status,
            args.severity,
            args.note,
            args.verification_evidence,
            args.verification_level,
            args.commit,
            args.files_changed,
            args.related_add,
            args.screenshots_add,
            args.title,
            args.summary,
            args.evidence_detail,
            args.recommendation,
        )
    )
    if not has_mutation:
        raise VaultError(
            "No update flags supplied. Specify at least one of --status, --severity, --note, "
            "--verification-evidence, --verification-level, --commit, --files-changed, --related-add, "
            "or --screenshots-add."
        )

    with vault_lock(vault_root):
        state = load_state(vault_root)
        issue = next((i for i in state["issues"] if i["id"] == issue_id), None)
        if issue is None:
            raise VaultError(f"Issue '{issue_id}' not found.")

        old_status = issue["status"]
        new_status = args.status.strip().lower() if args.status else old_status
        if new_status not in STATUSES:
            raise VaultError(f"Invalid status '{new_status}'. Allowed: {', '.join(STATUSES)}")

        if args.severity:
            sev = args.severity.strip().upper()
            if sev not in SEVERITIES:
                raise VaultError(f"Invalid severity '{sev}'. Allowed: {', '.join(SEVERITIES)}")
            issue["severity"] = sev

        # Leaving `verified` clears active verification state (historical records remain in `history`)
        if old_status == "verified" and new_status != "verified":
            issue["verification_evidence"] = ""
            issue["verification_level"] = ""
            issue["commit_sha"] = ""

        if args.verification_evidence:
            issue["verification_evidence"] = args.verification_evidence.strip()
        if args.verification_level:
            vlevel = args.verification_level.strip().lower()
            if vlevel not in EVIDENCE_LEVELS:
                raise VaultError(
                    f"Invalid verification-level '{vlevel}'. Allowed: {', '.join(EVIDENCE_LEVELS)}"
                )
            issue["verification_level"] = vlevel
        if args.commit:
            issue["commit_sha"] = normalize_single_line(args.commit)
        if args.files_changed:
            merged = sorted(set(issue["files_changed"]) | set(parse_csv_list(args.files_changed)))
            issue["files_changed"] = merged
        for field in ("title", "summary", "evidence_detail", "recommendation"):
            new_text = getattr(args, field)
            if new_text is not None:
                cleaned = normalize_single_line(new_text) if field == "title" else new_text.strip()
                if not cleaned:
                    raise VaultError(f"`{field}` cannot be emptied.")
                issue[field] = cleaned
                if field == "title":
                    issue["slug"] = slugify(cleaned)
        if args.screenshots_add:
            added_shots = normalize_screenshots(parse_csv_list(args.screenshots_add), vault_root)
            issue["screenshots"] = sorted(set(issue.get("screenshots", [])) | set(added_shots))
        if args.related_add:
            all_ids = {i["id"] for i in state["issues"]}
            to_add = [r.upper() for r in parse_csv_list(args.related_add)]
            for r in to_add:
                if r not in all_ids:
                    raise VaultError(f"Unknown related issue ID '{r}'.")
                if r == issue_id:
                    raise VaultError(f"Issue '{issue_id}' cannot link to itself.")
            issue["related_issues"] = sorted(set(issue["related_issues"]) | set(to_add), key=id_sort_key)

        if new_status == "verified":
            if not issue["verification_evidence"]:
                raise VaultError(
                    f"Refused: transitioning {issue_id} to `verified` requires `--verification-evidence`."
                )
            if not issue["verification_level"]:
                raise VaultError(
                    f"Refused: transitioning {issue_id} to `verified` requires explicit `--verification-level` "
                    f"({', '.join(EVIDENCE_LEVELS)}). Never infer verification level from discovery evidence."
                )

        now = utc_now()
        issue["status"] = new_status
        issue["updated_at"] = now
        event_name = "status_changed" if new_status != old_status else "updated"
        note = (args.note or "").strip() or (
            f"Transitioned {old_status} -> {new_status}"
            if new_status != old_status
            else "Updated issue details"
        )
        history_entry: dict[str, Any] = {
            "at": now,
            "event": event_name,
            "status": new_status,
            "note": note,
        }
        if new_status != old_status:
            history_entry["from_status"] = old_status
        if new_status == "verified":
            history_entry["verification_level"] = issue["verification_level"]
            history_entry["verification_evidence"] = issue["verification_evidence"]
            if issue["commit_sha"]:
                history_entry["commit_sha"] = issue["commit_sha"]
        elif args.commit:
            history_entry["commit_sha"] = issue["commit_sha"]

        issue["history"].append(history_entry)
        state["project"]["updated_at"] = now
        save_state(vault_root, state)
        if not args.no_sync:
            sync_vault(vault_root, state, catalog)

    emit(
        issue,
        args.json,
        f"Updated {issue['id']}: status={issue['status']} severity={issue['severity']}"
        + (f" commit={issue['commit_sha']}" if issue["commit_sha"] else ""),
    )


def cmd_sync(args: argparse.Namespace, catalog: dict[str, Any]) -> None:
    vault_root = vault_root_for(args.repo)
    with vault_lock(vault_root):
        state = load_state(vault_root)
        stats = sync_vault(vault_root, state, catalog)
    emit(
        {"vault": str(vault_root), "sync": stats},
        args.json,
        f"Synced vault at {vault_root} — written: {stats['written']}, unchanged: {stats['unchanged']}, removed: {stats['removed']}",
    )


def cmd_validate(args: argparse.Namespace, catalog: dict[str, Any]) -> None:
    vault_root = vault_root_for(args.repo)
    result = validate_vault(vault_root, catalog)
    lines = [f"Validation: {'OK' if result['ok'] else 'FAILED'} ({vault_root})"]
    for err in result["errors"]:
        lines.append(f"  ERROR: {err}")
    for warn in result["warnings"]:
        lines.append(f"  WARN:  {warn}")
    emit(result, args.json, "\n".join(lines))
    if not result["ok"]:
        sys.exit(1)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ux_vault.py",
        description="Manage the .ui_audit Obsidian Vault, mindmap, and UX issue tracker.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # init
    p_init = sub.add_parser("init", help="Initialize a .ui_audit Obsidian Vault in a target repository.")
    p_init.add_argument("--repo", required=True, help="Target repository path")
    p_init.add_argument("--project-name", default=None, help="Human-readable project name (defaults to directory name)")
    p_init.add_argument("--stack", default=None, help="Detected tech stack summary")
    p_init.add_argument("--language", default=None, help="Project working language for finding prose (e.g. en, tr)")
    p_init.add_argument("--gitignore", action="store_true", help="Opt-in: append .ui_audit/ to repo .gitignore")
    p_init.add_argument("--update", action="store_true", help="Update project metadata on an existing vault")
    p_init.add_argument("--force", action="store_true", help="Overwrite an existing vault state")
    p_init.add_argument("--json", action="store_true")
    p_init.set_defaults(func=cmd_init)

    # status
    p_status = sub.add_parser("status", help="Show vault summary metrics separated by Part I and Part II.")
    p_status.add_argument("--repo", required=True)
    p_status.add_argument("--json", action="store_true")
    p_status.set_defaults(func=cmd_status)

    # rules
    p_rules = sub.add_parser("rules", help="Query the UX Constitution catalog and register project rules.")
    rules_sub = p_rules.add_subparsers(dest="rules_command", required=True)

    p_rlist = rules_sub.add_parser("list", help="Filter and list constitution rules.")
    p_rlist.add_argument("--division", help="D1..D5")
    p_rlist.add_argument("--part", help="part1-product | part2-governance")
    p_rlist.add_argument("--archetype", help="Screen archetype tag")
    p_rlist.add_argument("--strictness", help="Must | Contextual")
    p_rlist.add_argument("--evidence", help="code | render | interaction (weakest evidence that settles the rule)")
    p_rlist.add_argument("--full", action="store_true", help="Include each rule's text, reason and example")
    p_rlist.add_argument("--repo", help="Include this repository's project rules (PRJ-###)")
    p_rlist.add_argument("--json", action="store_true")
    p_rlist.set_defaults(func=cmd_rules_list)

    p_rshow = rules_sub.add_parser("show", help="Show metadata for a single rule ID.")
    p_rshow.add_argument("rule_id")
    p_rshow.add_argument("--repo", help="Include this repository's project rules (PRJ-###)")
    p_rshow.add_argument("--json", action="store_true")
    p_rshow.set_defaults(func=cmd_rules_show)

    # page
    p_radd = rules_sub.add_parser("add", help="Register a project-specific rule (PRJ-###) described in PROJECT.md.")
    p_radd.add_argument("--repo", required=True)
    p_radd.add_argument("--id", required=True, help="PRJ-001")
    p_radd.add_argument("--title", required=True)
    p_radd.add_argument("--statement", required=True, help="What the rule requires")
    p_radd.add_argument("--why", required=True, help="Why this project has the rule")
    p_radd.add_argument("--division", required=True, help="D1..D5: the division that audits it")
    p_radd.add_argument("--part", help="part1-product (default) | part2-governance")
    p_radd.add_argument("--strictness", help="Must (default) | Contextual")
    p_radd.add_argument("--severity", help="Default severity P0..P3 (default P2)")
    p_radd.add_argument("--evidence", help="code (default) | render | interaction")
    p_radd.add_argument("--archetypes", help="Comma-separated archetypes (default: All)")
    p_radd.add_argument("--source", help="Where the rule is documented (default: PROJECT.md)")
    p_radd.add_argument("--update", action="store_true", help="Replace an existing project rule")
    p_radd.add_argument("--json", action="store_true")
    p_radd.set_defaults(func=cmd_rules_add)

    p_page = sub.add_parser("page", help="Manage the discovered page/screen inventory.")
    page_sub = p_page.add_subparsers(dest="page_command", required=True)

    p_padd = page_sub.add_parser("add", help="Add or update a single page/screen.")
    p_padd.add_argument("--repo", required=True)
    p_padd.add_argument("--id", help="Optional explicit ID (PG-001)")
    p_padd.add_argument("--name", required=True)
    p_padd.add_argument("--route", required=True)
    p_padd.add_argument("--archetypes", default=None, help="Comma-separated archetypes (default: All)")
    p_padd.add_argument("--frequency", default=None, help="high | medium | low (default: medium)")
    p_padd.add_argument("--environment", default=None, help="desktop | mobile | both (default: both)")
    p_padd.add_argument("--files", default=None, help="Comma-separated source file paths")
    p_padd.add_argument("--states", default=None, help="Comma-separated UI states (default: default)")
    p_padd.add_argument("--evidence", default=None, help="live-verified | visual-only | static-code (default: static-code)")
    p_padd.add_argument("--notes", default=None)
    p_padd.add_argument("--update", action="store_true", help="Allow updating existing explicit --id (preserves omitted fields)")
    p_padd.add_argument("--no-sync", action="store_true")
    p_padd.add_argument("--json", action="store_true")
    p_padd.set_defaults(func=cmd_page_add)

    p_pimp = page_sub.add_parser("import", help="Batch import pages from a JSON file.")
    p_pimp.add_argument("--repo", required=True)
    p_pimp.add_argument("--file", required=True)
    p_pimp.add_argument("--dedupe", action="store_true", help="Skip pages whose route already exists")
    p_pimp.add_argument("--update", action="store_true", help="Allow updating matching explicit IDs")
    p_pimp.add_argument("--no-sync", action="store_true")
    p_pimp.add_argument("--json", action="store_true")
    p_pimp.set_defaults(func=cmd_page_import)

    p_plist = page_sub.add_parser("list", help="List inventoried pages.")
    p_plist.add_argument("--repo", required=True)
    p_plist.add_argument("--archetype")
    p_plist.add_argument("--json", action="store_true")
    p_plist.set_defaults(func=cmd_page_list)

    # issue
    p_issue = sub.add_parser("issue", help="Manage detected UX & governance issues and tracker state.")
    issue_sub = p_issue.add_subparsers(dest="issue_command", required=True)

    p_iadd = issue_sub.add_parser("add", help="Record a single issue.")
    p_iadd.add_argument("--repo", required=True)
    p_iadd.add_argument("--id", help="Optional explicit ID (ISS-001)")
    p_iadd.add_argument("--page", required=True, help="PG-### or GLOBAL")
    p_iadd.add_argument("--division", required=True, help="D1..D5")
    p_iadd.add_argument("--severity", required=True, help="P0 | P1 | P2 | P3")
    p_iadd.add_argument("--status", default="open")
    p_iadd.add_argument("--part", help="part1-product | part2-governance (auto-inferred from rules if omitted)")
    p_iadd.add_argument("--title", required=True)
    p_iadd.add_argument("--rules", required=True, help="Comma-separated rule IDs")
    p_iadd.add_argument("--evidence", required=True, help="live-verified | visual-only | static-code")
    p_iadd.add_argument("--evidence-detail", required=True)
    p_iadd.add_argument("--files", default="")
    p_iadd.add_argument("--summary", required=True)
    p_iadd.add_argument("--recommendation", required=True)
    p_iadd.add_argument("--related", default="")
    p_iadd.add_argument("--verification-evidence", default="")
    p_iadd.add_argument("--verification-level", default="")
    p_iadd.add_argument("--commit", default="")
    p_iadd.add_argument("--files-changed", default="")
    p_iadd.add_argument("--screenshots", default="", help=f"Comma-separated images under .ui_audit/{EVIDENCE_DIR}/")
    p_iadd.add_argument("--no-sync", action="store_true")
    p_iadd.add_argument("--json", action="store_true")
    p_iadd.set_defaults(func=cmd_issue_add)

    p_iimp = issue_sub.add_parser("import", help="Batch import division findings from a JSON file.")
    p_iimp.add_argument("--repo", required=True)
    p_iimp.add_argument("--file", required=True)
    p_iimp.add_argument("--dedupe", action="store_true", help="Skip duplicate findings")
    p_iimp.add_argument("--no-sync", action="store_true")
    p_iimp.add_argument("--json", action="store_true")
    p_iimp.set_defaults(func=cmd_issue_import)

    p_ilist = issue_sub.add_parser("list", help="List issues with optional filters.")
    p_ilist.add_argument("--repo", required=True)
    p_ilist.add_argument("--status", help="Comma-separated statuses")
    p_ilist.add_argument("--severity", help="Comma-separated severities")
    p_ilist.add_argument("--max-severity", help="P0..P3")
    p_ilist.add_argument("--division")
    p_ilist.add_argument("--part")
    p_ilist.add_argument("--page")
    p_ilist.add_argument("--json", action="store_true")
    p_ilist.set_defaults(func=cmd_issue_list)

    p_inext = issue_sub.add_parser("next", help="Select the next highest-priority open/in_progress issue.")
    p_inext.add_argument("--repo", required=True)
    p_inext.add_argument("--part")
    p_inext.add_argument("--severity")
    p_inext.add_argument("--max-severity")
    p_inext.add_argument("--division")
    p_inext.add_argument("--page")
    p_inext.add_argument("--json", action="store_true")
    p_inext.set_defaults(func=cmd_issue_next)

    p_iupd = issue_sub.add_parser("update", help="Transition issue status and record verification proof.")
    p_iupd.add_argument("--repo", required=True)
    p_iupd.add_argument("--id", required=True)
    p_iupd.add_argument("--status", help="open | in_progress | verified | wont_fix | deferred")
    p_iupd.add_argument("--severity", help="P0 | P1 | P2 | P3")
    p_iupd.add_argument("--note", default="")
    p_iupd.add_argument("--verification-evidence", default="")
    p_iupd.add_argument("--verification-level", default="")
    p_iupd.add_argument("--commit", default="")
    p_iupd.add_argument("--files-changed", default="")
    p_iupd.add_argument("--related-add", default="")
    p_iupd.add_argument("--title", default=None, help="Correct the finding's title")
    p_iupd.add_argument("--summary", default=None, help="Correct the user-impact summary")
    p_iupd.add_argument("--evidence-detail", default=None, help="Correct the evidence detail")
    p_iupd.add_argument("--recommendation", default=None, help="Correct the recommendation")
    p_iupd.add_argument("--screenshots-add", default="", help=f"Comma-separated images under .ui_audit/{EVIDENCE_DIR}/")
    p_iupd.add_argument("--no-sync", action="store_true")
    p_iupd.add_argument("--json", action="store_true")
    p_iupd.set_defaults(func=cmd_issue_update)

    # sync
    p_sync = sub.add_parser("sync", help="Deterministically render all Obsidian vault notes, Canvas & mindmap.")
    p_sync.add_argument("--repo", required=True)
    p_sync.add_argument("--json", action="store_true")
    p_sync.set_defaults(func=cmd_sync)

    # validate
    p_val = sub.add_parser("validate", help="Validate state invariants, Canvas integrity & zero broken wikilinks.")
    p_val.add_argument("--repo", required=True)
    p_val.add_argument("--json", action="store_true")
    p_val.set_defaults(func=cmd_validate)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        catalog = load_catalog()
        merge_project_rules(catalog, getattr(args, "repo", None))
        args.func(args, catalog)
        return 0
    except VaultError as exc:
        if getattr(args, "json", False):
            print(json.dumps({"ok": False, "error": str(exc)}, indent=2, ensure_ascii=False))
        else:
            print(f"Error: {exc}", file=sys.stderr)
        return exc.exit_code


if __name__ == "__main__":
    sys.exit(main())
