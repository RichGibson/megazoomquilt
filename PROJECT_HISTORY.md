# MegaZoomQuilt Project History

## Project history

- **12/29/23**: First GitHub commit ("Initial commit"), then "Initial skeleton code for MegaZoomQuilt" the same evening. Repo: `github.com/RichGibson/megazoomquilt`.
- **12/29/23 – 06/27/25**: No commits for about 18 months.
- **06/27/25 – 06/29/25**: First viewer ("MVP of list of panoramas and primitive view page with leaflet viewer"), minimap, tile statistics, Y-axis flip fix, and `gigapan_downloader.py`. The first 8 panos were downloaded on 06/27/25.
- **03/09/26 – 03/21/26**: Downloading from gigapan.com in earnest. On 03/11/26: `bulk_download.py`, a parallel downloader that checks completeness, the gigapan list fetcher, and a UI redesign. On 03/21/26: `--reverse` flag for `bulk_download`.
- **Week of 03/23/26**: Imported local panos. A drive mounted at `/Volumes/bigeneration` was searched for local panos. It held 1,101 `.gigapan` files and 123 `.pano` (Autopano Giga) files. Local panos were given their own IDs starting at 1000001, above every gigapan.com ID, so they can't collide:
  - 1000001–1000215: existing `.gigapan` + `.data` tile trees, imported with `util/gigapan_import.py`
  - 1000216–1000273: large TIF files, tiled with gdal2tiles via `util/tile_image.py`
  - 1000274 and up: PSD files, tiled the same way
  - 312 of the week's 319 local panos were created on the evening of 03/27/26, the rest by 03/29/26.
- **04/07/26 – 04/21/26**: Most of the site work: themes, map page, tags and rule-based tagging (04/07); Cloudflare R2 tile and thumbnail support, bulk R2 upload (04/12); thumbnail generator (04/14); admin audit and QR redirector (04/16); image upload and lat/lng editing (04/17); WebP thumbnails and edit/admin restricted to localhost (04/21). gigapan.com downloads continued, peaking at 190 in the week of 04/27/26.
- **05/05/26 – 05/31/26**: Last of Rich's gigapan.com downloads; added 224 pano JSON files (05/05).
- **06/01/26 – 11/01/26**: Quiet: no downloads, 2 commits.
- **11/02/26 – 11/07/26**: Downloaded all of Molly's (56) and Jay's (41) gigapan.com panos. Added user profiles and per-user pages, the `--by-size` download order, a missing-tiles audit, `--complete-only` for R2 upload, and uploaded their panos to R2 (11/06–11/07).

Totals: 1,448 panos with tiles, made up of 1,129 from gigapan.com (Rich 1,031, Molly 56, Jay 41, plus 1 not in any profile list: 8) and 319 local. 116 commits: 2 in 2023 and 114 from 06/23/25 on.

## gigapan.com outages

gigapan.com has gone down and come back up several times during this project. As of 12/30/26 it is down again.

Sources: the only detailed download logs are `download.log` (03/11–03/14/26) and `profiles/molly/download.log` and `profiles/jay/download.log` (11/03–11/07/26). For other dates, gaps were found from the creation and modified times of the tile column folders (`static/panos/<id>/<z>/<x>/`) of gigapan.com panos. A gap in downloading can mean the site was down, or that the computer was asleep or the downloader wasn't running; the folder times can't tell these apart.

**Confirmed outage: from about 08:00 on 03/12/26**
- Until 08:06 on 03/12/26, panos were downloading normally, about 5–10 minutes each.
- The pano started at 08:06 (164466) ran for 12 hours and ended with 1,288 of 2,541 tiles missing.
- From 20:00, every pano failed with "could not verify (JSON missing?)" exactly 22.5 minutes after it started, which looks like requests timing out.
- One pano (117368) hung for 41 hours; the log ends at 16:01 on 03/14/26.
- The site was confirmed down on 03/13/26.
- Downloading resumed at 19:00 on 03/21/26 (the `--reverse` flag for `bulk_download` was committed that day). The site was back by then, but may have come back earlier.

**Gaps of more than a day with no tiles downloaded**

| From | To | Length | Cause |
|---|---|---|---|
| 03/12/26 08:00 | 03/21/26 19:00 | 9.4 days | Outage above; return date unknown |
| 05/05/26 02:00 | 05/21/26 20:00 | 16.8 days | Unknown: no log. Possibly an outage |
| 05/26/26 11:00 | 05/29/26 15:00 | 3.2 days | Unknown: no log |
| 05/30/26 | 11/03/26 | 5 months | Not an outage: Rich's list (1,031 panos) was complete by 05/30/26 |

About a dozen shorter gaps (half a day to a day) between 03/24 and 05/30/26 look more like overnight breaks or restarts.

**November 2026**: Molly's 56 panos downloaded cleanly in 3 hours on 11/03/26. Jay's first run (started 11/03/26 19:53) stopped partway, leaving 9 complete, 4 incomplete and 28 not started; there is a gap in downloading from 11/05/26 18:00 to 11/06/26 14:00. A restart at 14:34 on 11/06/26 finished the remaining 32 in 16.2 hours with 0 issues, but logged 70 "Read timed out" retries from www.gigapan.com, so the site was slow but up.

## Downloads and commits by week

How the numbers were made (12/30/26):

- **Panos**: a pano counts in the week its `static/panos/<pano_id>/0` directory was created (macOS birth time). Two machines were combined, with each pano counted once at its earliest date:
  - this machine: `~/todo/projects/megazoomquilt/static/panos` (1,448 panos with tiles)
  - `richgibson@100.122.172.106:/Users/richgibson/projects/megazoomquilt/static/panos` (151 panos with tiles, all also on this machine; its other folders hold only `.json` and thumbnails)
- **gigapan.com vs local**: IDs below 1000000 are gigapan.com panos; IDs 1000000 and up are local.
- **Owners**: from `profiles/<user>/gigapan_list.json`.
- **Commits**: all branches of the git repo, by author date.
- Weeks start on Monday. Weeks with no panos and no commits are included. The table starts at the first download; the only earlier commits are the 2 from week starting 12/25/23.

| Week starting | gigapan.com | Local | Commits | Notes |
|---|---|---|---|---|
| 06/23/25 | 8 | 0 | 6 | First 8 test downloads, same day as the first viewer (06/27/25). |
| 06/30/25 | 0 | 0 | 0 |  |
| 07/07/25 | 0 | 0 | 0 |  |
| 07/14/25 | 0 | 0 | 0 |  |
| 07/21/25 | 0 | 0 | 0 |  |
| 07/28/25 | 0 | 0 | 0 |  |
| 08/04/25 | 0 | 0 | 0 |  |
| 08/11/25 | 0 | 0 | 0 |  |
| 08/18/25 | 0 | 0 | 0 |  |
| 08/25/25 | 0 | 0 | 0 |  |
| 09/01/25 | 0 | 0 | 0 |  |
| 09/08/25 | 0 | 0 | 0 |  |
| 09/15/25 | 0 | 0 | 0 |  |
| 09/22/25 | 0 | 0 | 0 |  |
| 09/29/25 | 0 | 0 | 0 |  |
| 10/06/25 | 0 | 0 | 0 |  |
| 10/13/25 | 0 | 0 | 0 |  |
| 10/20/25 | 0 | 0 | 0 |  |
| 10/27/25 | 0 | 0 | 0 |  |
| 11/03/25 | 0 | 0 | 0 |  |
| 11/10/25 | 0 | 0 | 0 |  |
| 11/17/25 | 0 | 0 | 0 |  |
| 11/24/25 | 0 | 0 | 0 |  |
| 12/01/25 | 0 | 0 | 0 |  |
| 12/08/25 | 0 | 0 | 0 |  |
| 12/15/25 | 0 | 0 | 0 |  |
| 12/22/25 | 0 | 0 | 0 |  |
| 12/29/25 | 0 | 0 | 0 |  |
| 01/05/26 | 0 | 0 | 0 |  |
| 01/12/26 | 0 | 0 | 0 |  |
| 01/19/26 | 0 | 0 | 0 |  |
| 01/26/26 | 0 | 0 | 0 |  |
| 02/02/26 | 0 | 0 | 0 |  |
| 02/09/26 | 0 | 0 | 0 |  |
| 02/16/26 | 0 | 0 | 0 |  |
| 02/23/26 | 0 | 0 | 0 |  |
| 03/02/26 | 0 | 0 | 0 |  |
| 03/09/26 | 99 | 0 | 12 |  |
| 03/16/26 | 83 | 0 | 2 |  |
| 03/23/26 | 107 | 319 | 1 | Local: 312 created on 03/27/26 (IDs 1000001–1000316), imported from the bigeneration drive and tiled from TIF/PSD files; 7 more (IDs 1000317–1000324) after midnight on 03/28 and on 03/29. gigapan.com: 22 of the week's downloads were on 03/27/26. |
| 03/30/26 | 166 | 0 | 0 |  |
| 04/06/26 | 82 | 0 | 20 |  |
| 04/13/26 | 90 | 0 | 22 |  |
| 04/20/26 | 143 | 0 | 15 |  |
| 04/27/26 | 190 | 0 | 12 |  |
| 05/04/26 | 27 | 0 | 1 |  |
| 05/11/26 | 0 | 0 | 0 |  |
| 05/18/26 | 9 | 0 | 9 |  |
| 05/25/26 | 28 | 0 | 4 |  |
| 06/01/26 | 0 | 0 | 0 |  |
| 06/08/26 | 0 | 0 | 0 |  |
| 06/15/26 | 0 | 0 | 0 |  |
| 06/22/26 | 0 | 0 | 0 |  |
| 06/29/26 | 0 | 0 | 0 |  |
| 07/06/26 | 0 | 0 | 0 |  |
| 07/13/26 | 0 | 0 | 0 |  |
| 07/20/26 | 0 | 0 | 1 |  |
| 07/27/26 | 0 | 0 | 0 |  |
| 08/03/26 | 0 | 0 | 0 |  |
| 08/10/26 | 0 | 0 | 0 |  |
| 08/17/26 | 0 | 0 | 0 |  |
| 08/24/26 | 0 | 0 | 1 |  |
| 08/31/26 | 0 | 0 | 0 |  |
| 09/07/26 | 0 | 0 | 0 |  |
| 09/14/26 | 0 | 0 | 0 |  |
| 09/21/26 | 0 | 0 | 0 |  |
| 09/28/26 | 0 | 0 | 0 |  |
| 10/05/26 | 0 | 0 | 0 |  |
| 10/12/26 | 0 | 0 | 0 |  |
| 10/19/26 | 0 | 0 | 0 |  |
| 10/26/26 | 0 | 0 | 0 |  |
| 11/02/26 | 97 | 0 | 8 | All 97 are Molly's (56) and Jay's (41) gigapan.com panos. |
