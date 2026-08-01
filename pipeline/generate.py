import json, re, html, datetime
from xml.sax.saxutils import escape

recs = json.load(open("normalized.json"))
sel  = json.load(open("selection.json"))

# ---- Override Pafilia set per user's choice: Lana + Minthis x2 + Amorosa + Konia ----
def find(dev, needle):
    for r in recs:
        if r["dev"]==dev and needle in r["ref"]:
            return r
    raise SystemExit("not found: "+needle)

paf = [
    find("Pafilia","Lana Villa #V4"),
    find("Pafilia","Villa 12 (Type C)"),
    find("Pafilia","P1-424"),
    find("Pafilia","Amorosa Villas #18"),
]
# Pafilia CDN URLs end in &type=1 -> bazaraki rejects ("Unavailable image extension").
# Re-hosted in this repo's images/ folder with clean .jpg names.
RAW="https://raw.githubusercontent.com/rostivanich/bazaraki-feed/main/images/"
paf_imgs = {
    "Lana Villa #V4":        [RAW+f"lana-{n}.jpg" for n in range(1,7)],
    "Villa 12 (Type C)":     [RAW+f"minthis-{n}.jpg" for n in range(1,7)],
    "P1-424":                [RAW+f"minthis-{n}.jpg" for n in range(1,7)],
    "Konia Residences #Plot 7": [],
    "Amorosa Villas #18":    [RAW+f"amorosa-{n}.jpg" for n in range(1,9)],
}
paf_meta = {  # ref-needle -> (clean project name, clean town)
    "Lana Villa #V4":           ("Lana", "Yermasoyia"),
    "Villa 12 (Type C)":        ("Minthis Resort", "Tsada"),
    "P1-424":                   ("Minthis Resort", "Tsada"),
    "Konia Residences #Plot 7": ("Konia Residences", "Konia"),
    "Amorosa Villas #18":       ("Amorosa", "Latsi"),
}
for r in paf:
    for k,v in paf_imgs.items():
        if k in r["ref"]: r["imgs"]=v; r["nimg"]=len(v)
    for k,(pj,tw) in paf_meta.items():
        if k in r["ref"]: r["proj"]=pj; r["town"]=tw
sel["Pafilia"]=sorted(paf, key=lambda r:r["price"])

# ---- helpers ----
def clean_text(s):
    if not s: return ""
    s = html.unescape(s)
    s = re.sub(r"<[^>]+>", " ", s)          # strip HTML tags
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\s*\n\s*", "\n", s)
    return s.strip()

def norm_img(u):
    u=u.strip()
    if u.startswith("//"): return "https:"+u
    return u

# Developer names and complex/project names are deliberately NOT shown in title/description
# (buyers must not be able to reach the developer directly). Exact town/village IS shown.
# Project-brand area names are replaced with the real village.
def town_of(r):
    town = r["town"].split("/")[0].strip()
    return {"Venus Rock":"Kouklia","Kamares Village":"Tala"}.get(town, town)

def title_for(r):
    typ = "Villa" if r["rubric"]==678 else ("Penthouse" if r["typ"]=="8" else "Apartment")
    beds = "Studio" if str(r["beds"])=="0" else f"{r['beds']} bedroom"
    t = f"{beds} {typ} in {town_of(r)}"
    if r["pool"] and r["rubric"]==678:
        t += " with private pool"
    return re.sub(r"[\s\-,(]+$","",t[:70]).strip()

COND={"10":"Brand new","20":"Resale","30":"Under construction"}
ENE={"10":"A","15":"B+","20":"B","30":"C","40":"D","50":"E","60":"F","70":"G","90":"rating in progress","80":"N/A"}
SIGNATURE = "A.P ONE ISLAND ESTATES\nReg. 1216 | Lic 627"

def description_for(r):
    typ = "villa" if r["rubric"]==678 else ("penthouse" if r["typ"]=="8" else "apartment")
    beds = "studio" if str(r["beds"])=="0" else f"{r['beds']}-bedroom"
    town = town_of(r)
    parts=[]
    parts.append(f"An exclusive {beds} {typ} in {town}, Cyprus, a modern high-specification "
                 f"new-build property ideal for both comfortable living and investment.")
    feat=["Key features:"]
    feat.append(f"- {typ.capitalize()}, {beds}" + (f", {r['baths']} bathrooms" if r.get("baths") else ""))
    if r.get("area"): feat.append(f"- Covered area approx. {r['area']} m²")
    if r["rubric"]==678 and r.get("plot"): feat.append(f"- Plot approx. {r['plot']} m²")
    if r["pool"]: feat.append("- Private swimming pool")
    feat.append(f"- Location: {town}, Cyprus")
    feat.append("- " + ("Brand new, ready to move in" if r["cond"]=="10" else "Currently under construction"))
    feat.append(f"- Energy efficiency: {ENE[r['energy']]}")
    parts.append("\n".join(feat))
    parts.append("Presented by our agency. Contact us for viewings, floor plans and full price list.")
    parts.append(SIGNATURE)
    return escape("\n\n".join(parts), {'"':"&quot;","'":"&apos;"})

def ext_id(r):
    raw=f"{r['dev'][:3].lower()}-{r['ref']}"
    return re.sub(r"[^A-Za-z0-9]+","-",raw).strip("-")

def attrs_for(r):
    a=[]
    a.append(("type", r["typ"]))
    a.append(("number-of-bedrooms", str(r["beds"])))
    if r.get("baths"):
        b=min(int(re.sub(r"[^0-9]","",str(r["baths"])) or 0),5)
        if b: a.append(("number-of-bathrooms", str(b)))
    a.append(("condition", r["cond"]))
    if r.get("area"): a.append(("area", str(r["area"])))
    if r["rubric"]==678 and r.get("plot"): a.append(("plot-area", str(r["plot"])))
    a.append(("energy-efficiency", r["energy"]))
    if r.get("postcode"): a.append(("postalcode", str(r["postcode"])))
    # must-haves multi: pool(1), garden(2) for villa, balcony(7) for apartment
    mh=[]
    if r["pool"]: mh.append("1")
    mh.append("2" if r["rubric"]==678 else "7")
    a.append(("must-haves", ",".join(mh)))
    return a

def esc(s): return escape(str(s))

now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
out=['<?xml version="1.0" encoding="utf-8"?>','<root>']
count=0
for dev in ["Aristo","Leptos","Pafilia"]:
    for r in sel[dev]:
        count+=1
        out.append("  <list-item>")
        out.append(f"    <last_update>{now}</last_update>")
        out.append(f"    <external_id>{esc(ext_id(r))}</external_id>")
        imgs=[norm_img(u) for u in r["imgs"]][:16]
        if imgs:
            out.append("    <images>")
            for u in imgs: out.append(f"      <list-item>{esc(u)}</list-item>")
            out.append("    </images>")
        else:
            out.append("    <images></images>")
        out.append("    <status>active</status>")
        out.append(f"    <rubric>{r['rubric']}</rubric>")
        out.append(f"    <district>{r['district']}</district>")
        out.append(f"    <price>{r['price']:.2f}</price>")
        out.append(f"    <title>{esc(title_for(r))}</title>")
        out.append(f"    <description>{description_for(r)}</description>")
        out.append("    <phone_hide>0</phone_hide>")
        out.append("    <negotiable_price>0</negotiable_price>")
        out.append("    <exchange>0</exchange>")
        out.append("    <attrs>")
        for k,v in attrs_for(r):
            out.append(f"      <{k}>{esc(v)}</{k}>")
        out.append("    </attrs>")
        lat,lon=r.get("lat",""),r.get("lon","")
        if lat and lon:
            out.append(f"    <geometry><latitude>{esc(lat)}</latitude><longitude>{esc(lon)}</longitude></geometry>")
        else:
            out.append("    <geometry></geometry>")
        out.append("  </list-item>")
out.append("</root>")
open("bazaraki.xml","w",encoding="utf-8").write("\n".join(out))
print(f"Wrote bazaraki.xml with {count} ads")
# quick validation
import xml.etree.ElementTree as ET
t=ET.parse("bazaraki.xml"); root=t.getroot()
items=root.findall("list-item")
print("parsed OK, list-items:", len(items))
for it in items:
    tit=it.findtext("title");
    assert len(tit)<=70, ("title too long", tit)
    for req in ["external_id","status","rubric","district","price","title","description"]:
        assert (it.findtext(req) or "").strip()!="", ("missing "+req)
    a=it.find("attrs")
    for req in ["type","number-of-bedrooms","condition","area","energy-efficiency"]:
        assert a.find(req) is not None, ("missing attr "+req+" in "+it.findtext("external_id"))
print("all ads have required fields + attrs; titles <=70 chars")
