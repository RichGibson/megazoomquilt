"""
Download tiles for a single pano from R2 to local disk.

The pano directory and JSON must already exist locally (tile_base_url set).
Skips files already present locally (safe to resume partial downloads).

Usage:
    python3 util/download_one_r2.py 116811
    python3 util/download_one_r2.py 116811 --dry-run
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent / "static/panos"
R2_BASE  = "r2:megazoomquilt-panos/panos"


def download_pano(pano_id, dry_run=False):
    local_dir = BASE_DIR / str(pano_id)
    json_path = local_dir / f"{pano_id}.json"

    if not json_path.exists():
        print(f"ERROR: {json_path} not found — run pano fetch first")
        sys.exit(1)

    meta = json.load(open(json_path)).get("gigapan", {})
    if not meta.get("tile_base_url"):
        print(f"ERROR: tile_base_url not set in {pano_id}.json — pano may not be on R2")
        sys.exit(1)

    r2_path = f"{R2_BASE}/{pano_id}/"
    print(f"{'[dry-run] ' if dry_run else ''}Downloading {pano_id} from R2...")

    cmd = [
        "rclone", "copy",
        r2_path,
        str(local_dir) + "/",
        "--transfers", "64",
        "--checkers", "32",
        "--ignore-existing",
        "--exclude", ".complete",
        "--stats", "10s",
        "--stats-log-level", "NOTICE",
    ]
    if dry_run:
        cmd.append("--dry-run")

    print(f"  {' '.join(cmd)}")
    result = subprocess.run(cmd)
    if result.returncode != 0:
        print(f"ERROR: rclone exited with code {result.returncode}")
        sys.exit(1)

    print(f"Done: {pano_id}")


def main():
    parser = argparse.ArgumentParser(description="Download one pano's tiles from R2.")
    parser.add_argument("pano_id", help="Panorama ID to download")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be downloaded without doing it")
    args = parser.parse_args()

    download_pano(args.pano_id, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
