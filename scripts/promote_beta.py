#!/usr/bin/env python3
"""Promote a beta release to everyone.

Moves the `beta` entries of VERSION to the top of the `firmware` list in
version.json, and drops beta entries for the same hardware that are not newer
than VERSION (beta testers would never be offered them again). Nothing is
rebuilt: stable users download the same tagged bin the beta testers got.

Usage: python3 scripts/promote_beta.py v3.1.0
"""
import json
import re
import sys

SW_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")


def parse(version):
    m = SW_RE.match(version)
    return tuple(int(x) for x in m.groups()) if m else None


def promote(catalog, version):
    """Returns the promoted entries; raises ValueError when VERSION cannot be promoted."""
    target = parse(version)
    if target is None:
        raise ValueError(f"{version} is not vMAJOR.MINOR.PATCH")
    beta = catalog.get("beta") or []
    promoted = [e for e in beta if e.get("software") == version]
    if not promoted:
        raise ValueError(f"{version} is not in the beta list")
    hardware = {hw for e in promoted for hw in e.get("hardware", [])}

    stable = catalog.get("firmware") or []
    for entry in stable:
        ver = parse(entry.get("software", ""))
        shared = hardware.intersection(entry.get("hardware", []))
        if shared and ver is not None and ver >= target:
            raise ValueError(
                f"stable already has {entry['software']} for {', '.join(sorted(shared))}, "
                f"which is not older than {version}"
            )

    def stale(entry):
        ver = parse(entry.get("software", ""))
        return (
            ver is not None
            and ver <= target
            and set(entry.get("hardware", [])) <= hardware
        )

    catalog["firmware"] = promoted + stable
    remaining = [e for e in beta if not stale(e)]
    if remaining:
        catalog["beta"] = remaining
    else:
        catalog.pop("beta", None)
    return promoted


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    version = "v" + sys.argv[1].strip().lstrip("v")
    with open("version.json", encoding="utf-8") as f:
        catalog = json.load(f)
    try:
        promoted = promote(catalog, version)
    except ValueError as e:
        print(f"::error file=version.json::{e}")
        sys.exit(1)
    with open("version.json", "w", encoding="utf-8") as f:
        f.write(json.dumps(catalog, indent="\t") + "\n")
    hws = ", ".join(hw for e in promoted for hw in e["hardware"])
    print(f"Promoted {version} to stable for {hws}")


if __name__ == "__main__":
    main()
