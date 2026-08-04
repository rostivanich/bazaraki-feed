#!/usr/bin/env python3
"""Bazaraki feed validator — enforces ALL bazaraki XML-upload rules in one place.

Run BEFORE every push:                 python3 pipeline/validate_feed.py
Auto-fix what is safely fixable:       python3 pipeline/validate_feed.py --fix
  (--fix currently strips images whose URL does not end in .jpg/.jpeg/.png,
   e.g. the .webp bazaraki rejects, keeping the remaining valid photos.)

Exit code 0 = clean, 1 = blocking errors found.

────────────────────────── THE RULES (bazaraki ad-import) ──────────────────────────
Structure: <root> → one <list-item> per ad.
E1  external_id   present, unique across the feed (stable id per ad).
E2  status        present and equal to "active".
E3  rubric        present, one of the known sale/rent category ids.
E4  district      present, a positive integer (a bazaraki city_district id).
E5  price         present, a positive number.
E6  title         present, ≤ 70 chars, contains NO price / currency / phone / stop-words.
E7  description   present, ≤ 10000 chars.
E8  images        0–16 entries; EVERY url must END in .jpg / .jpeg / .png
                  (bazaraki validates by file extension → .webp/.gif/&type=1 are rejected).
E9  attrs         present with the required keys for the rubric:
                  678 & 3528 → type, number-of-bedrooms, condition, energy-efficiency, area.
W1  house rule    title/description should NOT name a developer or complex/project
                  (buyers would bypass the agency). Reported as a WARNING, not a block.
─────────────────────────────────────────────────────────────────────────────────────
"""
import sys, re, os
import xml.etree.ElementTree as ET

XML = os.path.join(os.path.dirname(__file__), "..", "bazaraki.xml")

VALID_RUBRICS = {"678", "3528", "681", "3529", "2405"}          # houses/apts sale + rent + commercial
IMG_OK = (".jpg", ".jpeg", ".png")
# bazaraki REQUIRES "area" (rejects the ad with: Field "attrs" errors: Attribute "area" is required).
REQUIRED_ATTRS = {"678": {"type", "number-of-bedrooms", "condition", "energy-efficiency", "area"},
                  "3528": {"type", "number-of-bedrooms", "condition", "energy-efficiency", "area"}}
TITLE_STOP = re.compile(r"(€|\$|£|\beur\b|\bfor sale\b|\bcheap\b|\burgent\b|\bprice\b|\+?\d[\d ]{6,}\d)", re.I)

# Known developer + complex/project brand words (house-rule leak check). Town/village
# names are intentionally NOT here — those are allowed and wanted in the ad.
BRAND_DENY = [
    "admare", "domo properties", "bbf", "aristo", "leptos", "pafilia", "garpozis",
    "hill rise", "hillrise", "elysian", "hadjivasilis", "prospecta", "cyperland",
    "property gallery", "cybarco", "compass developers", "reiwa", "atex", "askanis",
    "chris michael", "giovani", "marinakis", "art square", "livadiotis",
    "casa futura", "villa superior", "eden bay", "eden coast", "eden golf", "melania",
    "cavalli", "minthis", "amorosa",
    # NB: "One Island" is OUR OWN agency signature (A.P ONE ISLAND ESTATES) — allowed, not listed.
]
MAX_IMAGES = 16

def load():
    root = ET.parse(XML).getroot()
    return root, root.findall("list-item")

def validate(items):
    errors, warnings = [], []
    seen = {}
    for it in items:
        eid = (it.findtext("external_id") or "").strip()
        tag = eid or "(no external_id)"
        # E1
        if not eid:
            errors.append(f"{tag}: E1 missing external_id")
        else:
            seen[eid] = seen.get(eid, 0) + 1
        # E2
        if (it.findtext("status") or "").strip() != "active":
            errors.append(f"{tag}: E2 status must be 'active'")
        # E3
        rub = (it.findtext("rubric") or "").strip()
        if rub not in VALID_RUBRICS:
            errors.append(f"{tag}: E3 bad rubric {rub!r}")
        # E4
        dist = (it.findtext("district") or "").strip()
        if not re.fullmatch(r"\d+", dist) or int(dist or 0) <= 0:
            errors.append(f"{tag}: E4 district must be a positive int, got {dist!r}")
        # E5
        try:
            if float(it.findtext("price") or 0) <= 0:
                errors.append(f"{tag}: E5 price must be > 0")
        except ValueError:
            errors.append(f"{tag}: E5 price not a number: {it.findtext('price')!r}")
        # E6
        title = (it.findtext("title") or "").strip()
        if not title:
            errors.append(f"{tag}: E6 missing title")
        elif len(title) > 70:
            errors.append(f"{tag}: E6 title >70 chars ({len(title)})")
        elif TITLE_STOP.search(title):
            errors.append(f"{tag}: E6 title has price/phone/stop-word: {title!r}")
        # E7
        desc = it.findtext("description") or ""
        if not desc.strip():
            errors.append(f"{tag}: E7 missing description")
        elif len(desc) > 10000:
            errors.append(f"{tag}: E7 description >10000 chars ({len(desc)})")
        # E8
        imgs = [li.text or "" for li in it.findall("images/list-item")]
        if len(imgs) > 16:
            errors.append(f"{tag}: E8 too many images ({len(imgs)}>16)")
        for u in imgs:
            if not u.lower().split("?")[0].endswith(IMG_OK):
                errors.append(f"{tag}: E8 image extension not allowed: {u}")
        # E9
        req = REQUIRED_ATTRS.get(rub)
        if req is not None:
            attrs = it.find("attrs")
            have = {a.tag for a in attrs} if attrs is not None else set()
            miss = req - have
            if miss:
                errors.append(f"{tag}: E9 missing required attrs {sorted(miss)}")
        # W1 house-rule leak
        blob = (title + " " + desc).lower()
        for w in BRAND_DENY:
            if w in blob:
                warnings.append(f"{tag}: W1 possible developer/complex name in text: {w!r}")
    for eid, n in seen.items():
        if n > 1:
            errors.append(f"{eid}: E1 duplicate external_id (x{n})")
    return errors, warnings

def fix():
    """Auto-fix the two safely-fixable image rules:
       (a) strip images whose URL does not end in .jpg/.jpeg/.png (E8 extension),
       (b) cap each ad to MAX_IMAGES images, dropping the extras (E8 count).
    Returns (removed_bad_ext, trimmed_over_cap)."""
    src = open(XML, encoding="utf-8").read()
    # (a) disallowed extensions
    removed = 0
    for u in re.findall(r"[ \t]*<list-item>([^<]+)</list-item>\n", src):
        if u.startswith(("http", "//")) and not u.lower().split("?")[0].endswith(IMG_OK):
            line = re.search(r"[ \t]*<list-item>" + re.escape(u) + r"</list-item>\n", src)
            if line:
                src = src[:line.start()] + src[line.end():]
                removed += 1
    # (b) cap images per ad to MAX_IMAGES
    trimmed = 0
    def cap(m):
        nonlocal trimmed
        block = m.group(0)
        inner = re.findall(r"[ \t]*<list-item>[^<]*</list-item>\n", block)
        if len(inner) <= MAX_IMAGES:
            return block
        trimmed += len(inner) - MAX_IMAGES
        head = block[:block.index(inner[0])]
        tail = block[block.rindex(inner[-1]) + len(inner[-1]):]
        return head + "".join(inner[:MAX_IMAGES]) + tail
    src = re.sub(r"<images>.*?</images>", cap, src, flags=re.S)
    if removed or trimmed:
        open(XML, "w", encoding="utf-8").write(src)
    return removed, trimmed

def main():
    if "--fix" in sys.argv:
        removed, trimmed = fix()
        print(f"--fix: removed {removed} bad-extension image(s), trimmed {trimmed} over-cap image(s)")
    _, items = load()
    errors, warnings = validate(items)
    print(f"Feed: {len(items)} ads")
    for w in warnings:
        print("  ⚠ " + w)
    if errors:
        print(f"\n❌ {len(errors)} blocking error(s):")
        for e in errors:
            print("  • " + e)
        sys.exit(1)
    print(f"✅ All bazaraki rules pass ({len(warnings)} warning(s)).")

if __name__ == "__main__":
    main()
