#!/usr/bin/env python3
"""Copy a catalog skill to an explicit client skill directory without overwriting."""
import argparse
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]


def install(name, destination):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        raise ValueError("Invalid skill name")
    matches = list(ROOT.glob(f"plugins/*/skills/{name}/SKILL.md"))
    if len(matches) != 1:
        raise ValueError("Skill must exist exactly once in the catalog")
    target = Path(destination).expanduser() / name
    if target.exists() or target.is_symlink():
        raise FileExistsError(f"Refusing to overwrite {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(matches[0].parent, target, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill")
    parser.add_argument("--destination", required=True)
    args = parser.parse_args()
    try:
        print(install(args.skill, args.destination))
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Stopped: {exc}\n")
