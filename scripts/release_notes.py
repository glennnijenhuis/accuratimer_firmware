#!/usr/bin/env python3
"""Check release-notes.json, the "what's new" text the app and the website show.

Shape:
  {"firmware": [{"version": "v3.1.0", "date": "2026-12-16",
                 "nl": ["..."], "en": ["..."], "es": ["..."]}]}
Newest first. nl and en are required, es is optional (the website falls back
to en). Every firmware version in version.json from REQUIRED_FROM on needs an
entry, so a release without notes fails here and in the Release workflow.

Usage: python3 scripts/release_notes.py              check the file
       python3 scripts/release_notes.py --markdown v3.1.0   print that entry as Markdown
"""
import json
import re
import sys

SW_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
REQUIRED_LANGS = ("nl", "en")
OPTIONAL_LANGS = ("es",)
# Versions before this were released without notes.
REQUIRED_FROM = (3, 1, 0)


def version_tuple(v):
    m = SW_RE.match(v) if isinstance(v, str) else None
    return tuple(int(x) for x in m.groups()) if m else None


def check_notes(notes, catalog_versions):
    """Return a list of problems. catalog_versions: every software version in version.json."""
    problems = []
    entries = notes.get("firmware") if isinstance(notes, dict) else None
    if not isinstance(entries, list):
        return ['release-notes.json needs a "firmware" list']
    seen = []
    for i, e in enumerate(entries):
        where = f"firmware[{i}]"
        if not isinstance(e, dict):
            problems.append(f"{where} is not an object")
            continue
        ver = version_tuple(e.get("version"))
        if ver is None:
            problems.append(f'{where}: version "{e.get("version")}" is not vMAJOR.MINOR.PATCH')
            continue
        where = f'{where} ({e["version"]})'
        if seen and ver >= seen[-1]:
            problems.append(f"{where}: newest version must come first")
        seen.append(ver)
        if not isinstance(e.get("date"), str) or not DATE_RE.match(e["date"]):
            problems.append(f"{where}: date must be YYYY-MM-DD")
        for lang in REQUIRED_LANGS + OPTIONAL_LANGS:
            if lang not in e:
                if lang in REQUIRED_LANGS:
                    problems.append(f"{where}: missing {lang}")
                continue
            items = e[lang]
            if not isinstance(items, list) or not items or not all(
                isinstance(s, str) and s.strip() for s in items
            ):
                problems.append(f"{where}: {lang} must be a non-empty list of texts")
        unknown = set(e) - {"version", "date"} - set(REQUIRED_LANGS) - set(OPTIONAL_LANGS)
        if unknown:
            problems.append(f"{where}: unknown field(s) {', '.join(sorted(unknown))}")
        if all(isinstance(e.get(l), list) for l in REQUIRED_LANGS) and len(e["nl"]) != len(e["en"]):
            print(f"note: {where} has {len(e['nl'])} nl and {len(e['en'])} en lines")
    have = set(seen)
    for v in sorted({v for v in catalog_versions if version_tuple(v)}, key=version_tuple):
        if version_tuple(v) >= REQUIRED_FROM and version_tuple(v) not in have:
            problems.append(f"{v} is in version.json but has no release notes")
    return problems


def catalog_versions(catalog):
    out = []
    for key in ("firmware", "beta"):
        for e in catalog.get(key, []) if isinstance(catalog, dict) else []:
            if isinstance(e, dict) and isinstance(e.get("software"), str):
                out.append(e["software"])
    return out


def markdown(notes, version):
    """The entry as Markdown (Dutch, then English), or None when there is none."""
    for e in notes.get("firmware", []):
        if e.get("version") == version:
            nl = "\n".join(f"- {s}" for s in e["nl"])
            en = "\n".join(f"- {s}" for s in e["en"])
            return f"### Wat is nieuw\n\n{nl}\n\n### What's new\n\n{en}\n"
    return None


def main(argv):
    with open("release-notes.json", encoding="utf-8") as f:
        notes = json.load(f)
    if len(argv) == 3 and argv[1] == "--markdown":
        text = markdown(notes, "v" + argv[2].lstrip("v"))
        if text is None:
            print(f"no release notes for {argv[2]}", file=sys.stderr)
            return 1
        print(text)
        return 0
    with open("version.json", encoding="utf-8") as f:
        catalog = json.load(f)
    problems = check_notes(notes, catalog_versions(catalog))
    for p in problems:
        print(f"::error file=release-notes.json::{p}")
    if problems:
        print(f"{len(problems)} problem(s) in release-notes.json")
        return 1
    print("release-notes.json OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
