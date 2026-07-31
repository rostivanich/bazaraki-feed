#!/bin/bash
# Full rebuild of ../bazaraki.xml from the developer feeds.
# Usage:  cd pipeline && ./regenerate.sh   (add --fetch to re-download fresh feeds first)
set -e
cd "$(dirname "$0")"

if [ "$1" = "--fetch" ]; then ./fetch.sh; fi

# scripts read feeds from the current dir
cp feeds/aristo.xml feeds/leptos.xml feeds/pafilia.json .

python3 build.py        # feeds -> normalized.json  (price filter €1–2M, bazaraki field mapping)
python3 sel_pick.py     # normalized.json -> selection.json  (5 per developer, price spread + liquidity)
python3 generate.py     # -> bazaraki.xml  (bazaraki format; Pafilia images point to ../images/*.jpg)

cp bazaraki.xml ..      # publish into the repo root (the file bazaraki fetches)
rm -f aristo.xml leptos.xml pafilia.json
echo
echo "Rebuilt ../bazaraki.xml. Review, then from the repo root:"
echo "  git add -A && git commit -m 'update feed' && git push"
echo "NOTE: if you ADD a new Pafilia object, its photos must be downloaded into ../images/ as .jpg first"
echo "      (bazaraki rejects the media.pafilia.cn CDN URLs because they end in '&type=1', not '.jpg')."
