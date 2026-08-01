# Bazaraki XML feed — One Island Estates

Self-hosted XML feed imported by **bazaraki.com** (Profile → Settings → XML settings).
Live URL pasted in the cabinet:

```
https://raw.githubusercontent.com/rostivanich/bazaraki-feed/main/bazaraki.xml
```

Bazaraki re-fetches this file every ~1–3 hours and syncs the account to it.
**The feed is the master list:** any ad that must stay live has to be in this file.

## Current composition — 57 ads
| Group | Count | What |
|---|---|---|
| Developer picks (€1–2M) | 14 | Auto-selected sale objects: **Aristo** 5, **Leptos** 5, **Pafilia** 4 (villas + Limassol penthouses). external_id `ari-/lep-/paf-…` |
| One Island Estates own listings | 43 | The agency's own manually-created ads, pulled from the public profile (author 9107815) so bazaraki stops deleting them. external_id `oie-<id>` |

By category: 28 houses/villas (sale, rubric 678), 26 apartments (sale, 3528), 2 rentals (3529), 1 commercial (2405).

## Files
- `bazaraki.xml` — the feed (this is what bazaraki reads).
- `images/` — Pafilia photos re-hosted as `.jpg` (their CDN URLs end in `&type=1`, which bazaraki rejects).
- `pipeline/` — reproducible build: `build.py → sel_pick.py → generate.py` (the 14 developer picks),
  `merge_manual.py` (splice in the 43 own listings), `fetch.sh`, `regenerate.sh`, feed snapshots,
  `bazaraki_xml_format.txt`, and `pipeline/README.md` with all the reference IDs.

## ⚠️ Rule while the feed is connected
**Do not add ads through the bazaraki web form** — the next sync will delete them. Add every new ad to
this feed instead. To change anything (add/remove objects, prices, statuses), update `bazaraki.xml` and push —
the URL never changes, no re-login needed.

## Updating
- Developer picks: `cd pipeline && ./regenerate.sh --fetch`
- Own listings: re-scrape the profile and re-run `merge_manual.py` (needs a real browser — bazaraki is behind
  Cloudflare; see `pipeline/README.md`).
- Then from the repo root: `git add -A && git commit -m "update feed" && git push`.

Last verified: bazaraki **check link → Success 57 / Fail 0**.
