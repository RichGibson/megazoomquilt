#!/usr/bin/env python3
"""
r2_incomplete.py — List panoramas that are on R2 but have incomplete local tiles.

"On R2" means tile_base_url is set in the pano JSON.
"Incomplete" means local tile count < expected tile count from image dimensions.

Reads from static/audit_cache.json when available (run run_audit.py first to
populate/refresh it). Falls back to scanning static/panos directly.

Usage:
    python3 util/r2_incomplete.py
    python3 util/r2_incomplete.py --check-r2     # also query R2 for tile counts (slow)
    python3 util/r2_incomplete.py --no-cache      # skip cache, scan directly
    python3 util/r2_incomplete.py --json          # output JSON
    python3 util/r2_incomplete.py --ids-only      # just print pano IDs, one per line
"""

import argparse
import json
import math
import os
import subprocess
import sys
from pathlib import Path

BASE_DIR    = Path(__file__).resolve().parent.parent / "static" / "panos"
AUDIT_CACHE = Path(__file__).resolve().parent.parent / "static" / "audit_cache.json"
R2_BASE     = "r2:megazoomquilt-panos/panos"


def expected_tiles(width, height, levels):
    total = 0
    mz = levels - 1
    for z in range(levels):
        scale = 2 ** (mz - z)
        total += math.ceil(max(1, width // scale) / 256) * math.ceil(max(1, height // scale) / 256)
    return total


def count_local_tiles(pano_dir):
    total = 0
    for level_dir in pano_dir.iterdir():
        if level_dir.is_dir() and level_dir.name.isdigit():
            for _, _, files in os.walk(level_dir):
                for f in files:
                    ext = f.rsplit('.', 1)[-1].lower() if '.' in f else ''
                    if ext in ('jpg', 'jpeg', 'png'):
                        total += 1
    return total


def r2_tile_count(pano_id):
    result = subprocess.run(
        ["rclone", "size", f"{R2_BASE}/{pano_id}/", "--json"],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        return None
    try:
        return json.loads(result.stdout).get("count")
    except Exception:
        return None


def load_cache():
    if not AUDIT_CACHE.exists():
        return None
    try:
        return json.load(open(AUDIT_CACHE))
    except Exception:
        return None


def scan_panos():
    data = {}
    for entry in sorted(BASE_DIR.iterdir(), key=lambda e: int(e.name) if e.name.isdigit() else 0):
        if not entry.is_dir() or not entry.name.isdigit():
            continue
        pano_id = int(entry.name)
        json_path = entry / f"{pano_id}.json"
        if not json_path.exists():
            continue
        try:
            meta = json.load(open(json_path)).get("gigapan", {})
        except Exception:
            continue
        on_r2 = bool(meta.get("tile_base_url"))
        W = int(meta.get("width", 0))
        H = int(meta.get("height", 0))
        lvls = int(meta.get("levels", 0))
        exp = expected_tiles(W, H, lvls) if W and H and lvls else 0
        local = count_local_tiles(entry) if (entry / "0").is_dir() else 0
        data[str(pano_id)] = {"on_r2": on_r2, "local": local, "expected": exp}
    return data


def main():
    parser = argparse.ArgumentParser(
        description="List R2-uploaded panos with incomplete local tiles."
    )
    parser.add_argument("--check-r2", action="store_true",
                        help="Query R2 for actual tile counts via rclone (slow)")
    parser.add_argument("--no-cache", action="store_true",
                        help="Ignore audit_cache.json and scan static/panos directly")
    parser.add_argument("--json", action="store_true",
                        help="Output JSON")
    parser.add_argument("--ids-only", action="store_true",
                        help="Print pano IDs only, one per line")
    args = parser.parse_args()

    cache = None if args.no_cache else load_cache()
    if cache is None:
        print("Scanning static/panos directly (no cache)…", file=sys.stderr)
        cache = scan_panos()
    else:
        ts = cache.get("_generated_at", "unknown")
        print(f"Using audit cache (generated {ts})", file=sys.stderr)

    incomplete = []
    for key, entry in cache.items():
        if key.startswith("_"):
            continue
        if not entry.get("on_r2"):
            continue
        local = entry.get("local", 0)
        expected = entry.get("expected", 0)
        if expected and local < expected:
            incomplete.append({
                "pano_id": int(key),
                "local": local,
                "expected": expected,
                "missing": expected - local,
            })

    incomplete.sort(key=lambda r: r["pano_id"])

    if args.check_r2:
        print(f"Querying R2 for {len(incomplete)} panos…", file=sys.stderr)
        for i, rec in enumerate(incomplete, 1):
            count = r2_tile_count(rec["pano_id"])
            rec["r2"] = count
            if i % 10 == 0:
                print(f"  {i}/{len(incomplete)}…", file=sys.stderr)

    if args.ids_only:
        for r in incomplete:
            print(r["pano_id"])
        return

    if args.json:
        print(json.dumps(incomplete, indent=2))
        return

    if not incomplete:
        print("All R2-uploaded panos have complete local tile sets.")
        return

    if args.check_r2:
        print(f"{'pano_id':>10}  {'expected':>10}  {'local':>10}  {'r2':>10}  {'missing':>10}")
        print("-" * 57)
        for r in incomplete:
            r2 = str(r.get("r2")) if r.get("r2") is not None else "?"
            print(f"{r['pano_id']:>10}  {r['expected']:>10}  {r['local']:>10}  {r2:>10}  {r['missing']:>10}")
    else:
        print(f"{'pano_id':>10}  {'expected':>10}  {'local':>10}  {'missing':>10}")
        print("-" * 45)
        for r in incomplete:
            print(f"{r['pano_id']:>10}  {r['expected']:>10}  {r['local']:>10}  {r['missing']:>10}")

    print(f"\n{len(incomplete)} incomplete panos.", file=sys.stderr)


if __name__ == "__main__":
    main()
