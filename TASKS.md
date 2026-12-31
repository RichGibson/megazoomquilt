
# Get panos local

Goal: get a full local copy of every panorama's tiles onto this machine.

- some panoramas are not completely downloaded
- some panoramas are only on R2

Audit: [not_here.txt](not_here.txt) — 15 panos with missing tiles (44,043 tiles total), sorted by most-missing first. Updated 2026-11-07 (was 20 panos / 121,963 tiles on 2026-11-06). Regenerate with `python3 util/audit_missing.py static/panos > not_here.txt`.
(An older partial audit is in `missing_tiles.txt` with a different format.)

**Next steps:**

1. **Re-download from tiles.megazoomquilt.com** — the tiles are already served remotely. Use `util/gigapan_downloader.py` against each pano_id in `not_here.txt`. The 2 fully-absent panos (2013, 2014 — 0 tiles here) are highest priority. (2446 was a mistaken download — not Rich's — and was deleted 2026-11-07.)
2. **Check source .gigapan / .tif files** — several panos have `source_path` pointing to `/Volumes/bigeneration/...`. If that drive is available, re-tile locally with `util/tile_image.py` or `util/gigapan_import.py` rather than downloading.
3. **Investigate the 2 panos with no JSON** (`1000304`, `8`; `116800` now has its JSON) — they have directories but no metadata; can't audit or download without a JSON.
4. **Resume partial downloads** — 13 panos have some tiles but not all (9 are missing ≤ 66 tiles; 116825 is the big one at 26,068). Run the downloader in resume mode (it skips existing tiles) to fill in the gaps.

---

[missing_tiles.txt](missing_tiles.txt)
