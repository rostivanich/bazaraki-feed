# Bazaraki feed — pipeline (how it's built & how to update)

This folder rebuilds the published feed `../bazaraki.xml` from three Cyprus developer feeds.
Live feed URL (pasted in bazaraki Profile → Settings → XML settings):
`https://raw.githubusercontent.com/rostivanich/bazaraki-feed/main/bazaraki.xml`

## Files
- `fetch.sh` — re-download the 3 developer feeds into `feeds/`.
- `build.py` — parse feeds → `normalized.json`. Keeps only **€1,000,000–2,000,000** SALE units, maps every
  field to bazaraki (rubric, district id, type, condition, energy, area, images, geo…).
- `sel_pick.py` — pick **5 per developer**, spread across the price band, ranked by liquidity
  (more photos, key-ready, 3-bed villas / 1–2-bed apartments), max 2 per town.
- `ad_standard.py` — **the single ad standard**: `build_item()` / `std_title()` / `std_description()`.
  Every ad (developer + own) goes through it → one house style, no developer/complex names, agency
  signature. See `AD_TEMPLATE_SAMPLE.md` for the rules and a rendered example.
- `generate.py` — builds the **whole 57-ad feed**: 14 developer picks (from the feeds) + 43 own listings
  (from `manual_ads_snapshot.json` + `district_id2name.json`), all emitted via `ad_standard.build_item`.
  Pafilia photos point to `../images/*.jpg`.
- `district_id2name.json` — bazaraki city_district id → town name (for the own-listing town labels).
- `regenerate.sh` — runs the whole chain and copies the result to the repo root. `--fetch` refreshes feeds.
- `merge_manual.py` — *superseded* by generate.py's unified build (kept for history).
- `manual_ads_snapshot.json` — snapshot of the 43 One Island Estate manual ads (author 9107815), pulled
  from bazaraki's own `/api/items/<id>/` (rubric, district, price, attrs, images, description, coords).
- `feeds/` — point-in-time snapshots (2026-08-01) so a rebuild works even if a feed URL changes.
- `bazaraki_xml_format.txt` — bazaraki's official XML format doc (verbatim).

## Re-scraping the agency's own listings (for merge_manual.py)
Bazaraki is behind Cloudflare, so this needs a real browser (not curl). In a browser on bazaraki.com:
1. Open `https://www.bazaraki.com/items/author/9107815/` — collect every `/adv/<id>/` id on the page.
2. For each id `fetch('/api/items/<id>/')`; keep those whose `external_id` is empty (the manual ones —
   ours start with `ari-/lep-/paf-`). Save `{id, rubric, district: city_districts[0], price, title, desc,
   neg, exch, wa, lat, lon, attrs (strip attrs__ prefix), imgs: images[].orig}` → `manual_ads_snapshot.json`.
3. Run `python3 merge_manual.py` (title stop-words like "for sale" are stripped; images capped at 24).

## Update the feed (one flow)
```bash
cd pipeline
./regenerate.sh --fetch          # rebuild ../bazaraki.xml from fresh feeds
cd ..
git add -A && git commit -m "update feed" && git push
```
Same URL, bazaraki re-fetches within ~1–3h. `gh`/git are already authenticated as `rostivanich`.

## Current published set (2026-08-01): 14 ads
Aristo 5 (villas Paphos/Venus Rock/Limassol), Leptos 5 (villas + 2 Cavalli Tower apartments Limassol),
Pafilia 4 (Lana / Minthis×2 / Amorosa). Konia was dropped (no photos). All 14 have photos.

## Key bazaraki reference (discovered — see also memory `bazaraki-xml-upload-format`)
- **SALE rubrics:** Houses/villas = **678**, Apartments/flats = **3528** (rent = 681 / 3529).
- **Required attrs (both):** `type` (678: 9=Villa; 3528: 5=Apartment,8=Penthouse), `number-of-bedrooms`,
  `condition` (10=Brand new,20=Resale,30=Under construction), `area` (int m²),
  `energy-efficiency` (10=A,15=B+,20=B,30=C,40=D,50=E,60=F,70=G,90=In Progress,80=N/A).
- **District ids** from `/api/items/all_cities_districts/`. Used: Pegeia 5372, Venus Rock/Kouklia 5835,
  Limassol Marina 5690, Tsada 5081, Tala 5154, Chlorakas 5568, Germasogeia 5459, Konia 5030, Latsi 5744.
- **Title:** ≤70 chars, no stop-words (no "for sale/price/urgent…"). **Description:** escape & < > ' ", no HTML.
- **Images gotcha:** bazaraki validates the image URL **by its file extension** — the URL must END in
  `.jpg`/`.png`. Pafilia's `media.pafilia.cn/...img.php?...&type=1` URLs were rejected, so those photos are
  re-hosted in `../images/` as real `.jpg` files.
- bazaraki is behind Cloudflare (curl/WebFetch → 403); reach its APIs via a real browser same-origin fetch.
