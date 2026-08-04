#!/usr/bin/env python3
"""Photo quality gate — catch developer LOGOS and blank/low-content images before publish.

Run:  python3 pipeline/check_photos.py        (exit 1 if any hard-junk image is found)

WHY THIS EXISTS
A developer feed once put the DOMO *logo* as a listing's cover photo, and BBF feeds carry
floor plans and near-blank graphics. This scans every feed image that lives in this repo's
images/ folder and measures three cheap signals on a 220px thumbnail:
  * dom  — fraction of pixels sharing the single most common colour (logos/plans: huge white bg)
  * uniq — number of distinct quantised colours (logos: a handful; photos: hundreds)
  * cf   — Hasler–Süsstrunk colourfulness (logos/line-plans: near 0; photos: 20+)

CLASSIFICATION
  LOGO/blank  (BLOCKS):  dom >= 0.82 AND uniq <= 32 AND cf < 20   → almost certainly a logo/solid graphic
  suspect     (WARNS):   dom >= 0.75 AND uniq <= 60,  OR  cf < 8   → likely a plan / mono / near-blank

LIMITS (be honest): this canNOT flag generic stock photos (a real photo of a coffee cup),
text-over-photo marketing banners, or fully-coloured floor plans — those are real photographs
to a pixel test. For those, review a contact sheet by eye. This gate is the safety net for the
worst, most embarrassing cases (logos, blanks, line-drawing plans).
"""
import os, sys, math, statistics as st
import xml.etree.ElementTree as ET
from collections import Counter
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

REPO = os.path.join(os.path.dirname(__file__), "..")
XML = os.path.join(REPO, "bazaraki.xml")
IMG_DIR = os.path.join(REPO, "images")
RAW_PREFIX = "https://raw.githubusercontent.com/rostivanich/bazaraki-feed/main/images/"

def metrics(path):
    im = Image.open(path).convert("RGB"); im.thumbnail((220, 220))
    px = list(im.getdata()); n = len(px)
    q = Counter((r >> 4, g >> 4, b >> 4) for r, g, b in px)
    dom = q.most_common(1)[0][1] / n
    uniq = len(q)
    rg = [abs(r - g) for r, g, b in px]
    yb = [abs((r + g) / 2 - b) for r, g, b in px]
    cf = math.sqrt(st.pstdev(rg) ** 2 + st.pstdev(yb) ** 2) + 0.3 * math.sqrt(st.mean(rg) ** 2 + st.mean(yb) ** 2)
    return dom, uniq, cf

def classify(dom, uniq, cf):
    if dom >= 0.82 and uniq <= 32 and cf < 20:
        return "LOGO"          # blocks
    if (dom >= 0.75 and uniq <= 60) or cf < 8:
        return "SUSPECT"       # warns
    return None

def main():
    items = ET.parse(XML).getroot().findall("list-item")
    errors, warnings, checked = [], [], 0
    for it in items:
        eid = it.findtext("external_id")
        for li in it.findall("images/list-item"):
            url = (li.text or "").strip()
            if not url.startswith(RAW_PREFIX):
                continue  # only images we host locally can be pixel-checked
            path = os.path.join(IMG_DIR, url[len(RAW_PREFIX):])
            if not os.path.exists(path):
                continue
            checked += 1
            dom, uniq, cf = metrics(path)
            k = classify(dom, uniq, cf)
            line = f"{eid}  {os.path.basename(path)}  (dom={dom:.2f} uniq={uniq} cf={cf:.0f})"
            if k == "LOGO":
                errors.append("LOGO/blank graphic → " + line)
            elif k == "SUSPECT":
                warnings.append("suspect plan/mono → " + line)
    print(f"Checked {checked} locally-hosted images across {len(items)} ads")
    for w in warnings:
        print("  ⚠ " + w)
    if errors:
        print(f"\n❌ {len(errors)} logo/blank image(s) — remove before publishing:")
        for e in errors:
            print("  • " + e)
        sys.exit(1)
    print(f"✅ No logo/blank images ({len(warnings)} suspect to eyeball).")

if __name__ == "__main__":
    main()
