#!/usr/bin/env python3
"""Validate version.json against the bins the app will download.

The app reads version.json from main, takes the FIRST entry whose `hardware`
list contains the device's hardware version, and downloads
raw.githubusercontent.com/<repo>/<software>/<hardware>.bin, i.e. the file at
the git tag named after the software version. This script checks that every
entry resolves to a real ESP32 image at that tag, and that the first entry per
hardware is the newest. Optional `sha256` and `size` fields are verified when
present.

An optional top-level `beta` list has the same shape. App versions from
before the beta channel never read it; apps with "Beta firmware" switched on
offer the newest version from `firmware` and `beta` together. Promote a beta
to everyone with the "Promote beta" workflow (scripts/promote_beta.py).

Run from a full clone with tags: python3 scripts/validate_catalog.py
"""
import hashlib
import json
import re
import subprocess
import sys

SW_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")
HW_RE = re.compile(r"^v\d+\.\d+$")
ESP_IMAGE_MAGIC = 0xE9

errors = []


def err(msg):
    errors.append(msg)
    print(f"::error file=version.json::{msg}")


def blob_at(ref, path):
    r = subprocess.run(["git", "show", f"{ref}:{path}"], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def tag_exists(tag):
    return subprocess.run(
        ["git", "rev-parse", "-q", "--verify", f"refs/tags/{tag}"],
        capture_output=True,
    ).returncode == 0


def validate_entries(entries, list_name):
    """Check one catalog list. Returns hardware -> [(version tuple, version)], newest first."""
    seen_per_hw = {}  # hardware -> list of (software tuple, software string)
    for i, entry in enumerate(entries):
        where = f"{list_name}[{i}]"
        if not isinstance(entry, dict):
            err(f"{where} is not an object")
            continue
        sw = entry.get("software")
        hws = entry.get("hardware")
        m = SW_RE.match(sw) if isinstance(sw, str) else None
        if not m:
            err(f'{where}: software "{sw}" is not vMAJOR.MINOR.PATCH')
            continue
        if not isinstance(hws, list) or not hws:
            err(f"{where} ({sw}): hardware must be a non-empty list")
            continue
        if not tag_exists(sw):
            err(f"{where}: tag {sw} does not exist, so the app cannot download it")
            continue
        for hw in hws:
            if not isinstance(hw, str) or not HW_RE.match(hw):
                err(f'{where} ({sw}): hardware "{hw}" is not vMAJOR.MINOR')
                continue
            data = blob_at(sw, f"{hw}.bin")
            if data is None:
                err(f"{where}: {hw}.bin is missing at tag {sw}")
                continue
            if not data or data[0] != ESP_IMAGE_MAGIC:
                err(f"{where}: {hw}.bin at tag {sw} is not an ESP32 image (magic byte)")
            if "sha256" in entry or "size" in entry:
                # v2 catalog fields describe one file; only meaningful with one hardware.
                if len(hws) != 1:
                    err(f"{where} ({sw}): sha256/size need exactly one hardware per entry")
                if "sha256" in entry and hashlib.sha256(data).hexdigest() != entry["sha256"]:
                    err(f"{where}: sha256 does not match {hw}.bin at tag {sw}")
                if "size" in entry and len(data) != entry["size"]:
                    err(f"{where}: size {entry['size']} does not match {hw}.bin at tag {sw} ({len(data)})")
            prev = seen_per_hw.setdefault(hw, [])
            ver = tuple(int(x) for x in m.groups())
            if prev and ver >= prev[-1][0]:
                err(
                    f"{where}: {sw} for {hw} comes after {prev[-1][1]}; the app takes the "
                    f"first entry per hardware, so the newest must come first"
                )
            if any(v == ver for v, _ in prev):
                err(f"{where}: {sw} is listed twice for {hw}")
            prev.append((ver, sw))
    return seen_per_hw


def main():
    try:
        with open("version.json", encoding="utf-8") as f:
            catalog = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        err(f"version.json is not valid JSON: {e}")
        return

    entries = catalog.get("firmware") if isinstance(catalog, dict) else None
    if not isinstance(entries, list) or not entries:
        err('version.json needs a non-empty "firmware" list')
        return

    stable = validate_entries(entries, "firmware")

    beta_entries = catalog.get("beta", [])
    if not isinstance(beta_entries, list):
        err('"beta" must be a list when present')
        beta_entries = []
    beta = validate_entries(beta_entries, "beta") if beta_entries else {}
    for hw, versions in sorted(beta.items()):
        newest_beta = versions[0]
        newest_stable = stable.get(hw, [None])[0]
        if newest_stable is not None and newest_beta[0] <= newest_stable[0]:
            print(
                f"note: beta {newest_beta[1]} for {hw} is not newer than stable "
                f"{newest_stable[1]}, so beta testers get {newest_stable[1]}"
            )
        else:
            print(f"{hw}: beta testers get {newest_beta[1]}")

    seen_per_hw = stable
    for hw, versions in sorted(seen_per_hw.items()):
        latest = versions[0][1]
        print(f"{hw}: app offers {latest}")
        # The app downloads the file at the tag, not the one on main. A re-upload on
        # main under the same version never reaches anyone.
        at_tag = blob_at(latest, f"{hw}.bin")
        on_head = blob_at("HEAD", f"{hw}.bin")
        if at_tag is not None and on_head is not None and at_tag != on_head:
            print(
                f"::warning file={hw}.bin::{hw}.bin here differs from {hw}.bin at tag {latest}. "
                f"The app downloads the tag's file; publish a new version instead of overwriting."
            )


if __name__ == "__main__":
    main()
    if errors:
        print(f"{len(errors)} problem(s) in version.json")
        sys.exit(1)
    print("version.json OK")
