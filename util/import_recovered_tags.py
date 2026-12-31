#!/usr/bin/env python3
"""
import_recovered_tags.py — Preview (and optionally add) tags recovered from the old panosite database.

Reads util/recovered_tags.json. By default nothing in static/panos is changed: it prints
a summary and writes an HTML preview with thumbnails to reports/recovered_tags_preview.html.

Each pano is put in one of two groups:
  likely   at least one recovered tag fits the pano's name, description or current tags
  review   no tag fits, a neighbouring pano fits better, two tag sets landed on one pano,
           or a year in a tag differs from the pano's year

util/recovered_tags_decisions.json holds hand-checked results: "ok" (accept), "set" (use these
tags instead), "reject" (add nothing) and "hold" (stay in review). A wrong year always stays in review.

Tags are additive — existing tags are never removed. If a recovered tag is only a different
spelling of a tag already in use (burningman / burning_man), the most common current spelling is used.

Usage:
    python util/import_recovered_tags.py                      # preview only
    python util/import_recovered_tags.py --apply              # write the "likely" group
    python util/import_recovered_tags.py --apply --skip 588,590
    python util/import_recovered_tags.py --apply --include-review
"""

import argparse
import html
import json
import re
import shutil
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = Path(__file__).resolve().parent / "recovered_tags.json"
DECISIONS = Path(__file__).resolve().parent / "recovered_tags_decisions.json"
REPORT = ROOT / "reports" / "recovered_tags_preview.html"
NOISE = {"upload", "0.4.3865"}  # left by the uploader software, not real tags


def key(tag):
    """Compare tags ignoring case, spaces and punctuation."""
    return re.sub(r"[\W_]", "", tag.lower())


def tag_year(tag):
    m = re.search(r"(20[01]\d)$", tag) or re.match(r"(?:pda|roboe|arse|makerfaire)(\d\d)$", tag)
    return int(m[1]) % 100 + 2000 if m else None


def pano_years(pano):
    """Years in the title, else the year taken, else the year uploaded."""
    named = {int(y) for y in re.findall(r"(?<!\d)(20[01]\d)(?!\d)", pano.get("name") or "")}
    date = pano.get("taken_at") or pano.get("created_at") or ""
    return named or ({int(date[:4])} if date[:4].isdigit() else set())


def backup_json(path):
    """Same scheme as app.py: id.bak, then id.bk1, id.bk2 …"""
    target, n = path.with_suffix(".bak"), 0
    while target.exists():
        n += 1
        target = path.with_suffix(f".bk{n}")
    shutil.copy2(path, target)


def load_panos(panos_dir):
    panos = {}
    for d in panos_dir.iterdir():
        f = d / f"{d.name}.json"
        if f.exists():
            try:
                panos[d.name] = (f, json.loads(f.read_text()))
            except ValueError as e:
                print(f"Skipping unreadable {f}: {e}")
    return panos


def build_plan(entries, panos, decisions=None):
    decisions = decisions or {}
    fixed, reject = decisions.get("set", {}), decisions.get("reject", {})
    hold, ok = decisions.get("hold", {}), set(decisions.get("ok", []))
    usage = Counter(t for _, d in panos.values() for t in d.get("gigapan", d).get("tags") or [])
    spelling = {}
    for tag, _ in usage.most_common():
        spelling.setdefault(key(tag), tag)

    landed = Counter(str(e["gigapan_id"]) for e in entries)
    plan, respelled, missing = {}, Counter(), []
    for e in entries:
        pid = str(e["gigapan_id"])
        if pid not in panos:
            missing.append(pid)
            continue
        pano = panos[pid][1].get("gigapan", panos[pid][1])
        existing = list(pano.get("tags") or [])
        if pid in reject:
            continue
        row = plan.setdefault(pid, {"name": html.unescape(pano.get("name") or ""),
                                    "existing": existing, "add": [], "why": []})
        have = {key(t) for t in existing + row["add"]}
        for tag in (t.strip("'\",") for raw in fixed.get(pid, e["recovered_tags"]) for t in raw.split()):
            if not key(tag) or tag in NOISE or key(tag) in have:
                continue
            use = spelling.get(key(tag), tag)
            if use != tag:
                respelled[(tag, use)] += 1
            row["add"].append(use)
            have.add(key(tag))
        reasons = [("two tag sets landed here", landed[pid] > 1),
                   ("no tag fits the text", not e["tags_matching_text"]),
                   ("a neighbouring pano fits better", e["neighbour_fits_better"])]
        if pid in hold:
            reasons = [(hold[pid], True)]
        elif pid in ok or pid in fixed:
            reasons = []
        years = pano_years(pano) | {y for y in map(tag_year, existing) if y}
        reasons.append(("tag year differs from the pano's year",
                        any(tag_year(t) and years and tag_year(t) not in years for t in row["add"])))
        row["why"] += [r for r, hit in reasons if hit and r not in row["why"]]
    return {p: r for p, r in plan.items() if r["add"]}, respelled, missing


def write_report(plan, panos, path):
    esc = html.escape
    cards = []
    for pid, r in sorted(plan.items(), key=lambda x: (not x[1]["why"], int(x[0]))):
        folder = panos[pid][0].parent
        thumb = next((t for t in (folder / f"{pid}_thumb.webp", folder / f"{pid}_thumb.jpg") if t.exists()), None)
        img = f'<img loading="lazy" alt="" src="{esc(thumb.as_uri())}">' if thumb else "<i>no thumbnail</i>"
        cards.append(
            f'<div class="card {"review" if r["why"] else "likely"}">{img}<div>'
            f'<a href="http://localhost:5001/view/{pid}">{pid}</a> <b>{esc(r["name"])}</b><br>'
            f'<span class="add">+ {esc(", ".join(r["add"]))}</span><br>'
            f'<small>now: {esc(", ".join(r["existing"]) or "no tags")}</small>'
            + (f'<br><small class="why">{esc("; ".join(r["why"]))}</small>' if r["why"] else "")
            + "</div></div>")
    n = sum(bool(r["why"]) for r in plan.values())
    path.parent.mkdir(exist_ok=True)
    path.write_text(f"""<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Recovered tags preview</title>
<style>body{{font:15px system-ui;margin:1.5rem;background:#fff;color:#222}}
.card{{display:flex;gap:1rem;padding:.6rem;border-bottom:1px solid #ddd}}
img{{width:220px;max-height:150px;object-fit:contain;background:#eee;flex:none}}
.add{{color:#06662b;font-weight:600}}.why{{color:#a33}}small{{color:#555}}
.only-review .likely,.only-likely .review{{display:none}}</style>
<body><h1>Recovered tags preview</h1><p>Nothing has been changed.
<button onclick="document.body.className=''">All ({len(plan)})</button>
<button onclick="document.body.className='only-review'">Review ({n})</button>
<button onclick="document.body.className='only-likely'">Likely ({len(plan) - n})</button></p>
{"".join(cards)}</body></html>""")


def main():
    ap = argparse.ArgumentParser(description="Preview or add tags recovered from the old panosite database.")
    ap.add_argument("--apply", action="store_true", help="write tags (default: preview only)")
    ap.add_argument("--include-review", action="store_true", help="with --apply, also write the review group")
    ap.add_argument("--skip", default="", help="comma-separated pano IDs to leave alone")
    ap.add_argument("--panos-dir", type=Path, default=ROOT / "static" / "panos")
    ap.add_argument("--report", type=Path, default=REPORT)
    args = ap.parse_args()

    panos = load_panos(args.panos_dir.resolve())
    plan, respelled, missing = build_plan(json.loads(SOURCE.read_text()), panos,
                                          json.loads(DECISIONS.read_text()) if DECISIONS.exists() else None)
    skip = {s.strip() for s in args.skip.split(",") if s.strip()}
    plan = {p: r for p, r in plan.items() if p not in skip}

    for label, group in (("likely", [r for r in plan.values() if not r["why"]]),
                         ("review", [r for r in plan.values() if r["why"]])):
        print(f"{label}: {len(group)} panos, {sum(len(r['add']) for r in group)} tags to add")
    print("Most added:", ", ".join(f"{t} {n}" for t, n in Counter(t for r in plan.values() for t in r["add"]).most_common(15)))
    print("Respelled:", ", ".join(f"{a} → {b} ({n})" for (a, b), n in respelled.most_common()) or "none")
    if missing:
        print("Not in megazoomquilt:", ", ".join(missing))

    if not args.apply:
        write_report(plan, panos, args.report)
        print(f"\nPreview only, no pano files changed. Open {args.report}")
        return

    written = 0
    for pid, r in plan.items():
        if r["why"] and not args.include_review:
            continue
        path, data = panos[pid]
        data.get("gigapan", data)["tags"] = sorted(r["existing"] + r["add"])
        backup_json(path)
        path.write_text(json.dumps(data, indent=2))
        written += 1
    print(f"\nUpdated {written} pano files; a backup of each is beside it. Restart the app to see the tags.")


if __name__ == "__main__":
    main()
