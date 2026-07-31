import xml.etree.ElementTree as ET, re, json

def money(s):
    if not s: return None
    d = re.sub(r"[^0-9.]", "", s.replace(",", ""))
    try: return float(d)
    except: return None

def rint(s):
    v = money(s)
    return int(round(v)) if v else None

LO, HI = 1_000_000, 2_000_000

# town(lower) -> bazaraki city_district id + postcode. Includes manual overrides for project areas.
LOC = {
    "pegeia":(5372,8575),"peyia":(5372,8575),"coral bay":(5372,8575),
    "latsi":(5744,8830),"tsada":(5081,8540),"tala":(5154,8577),
    "kamares village":(5154,8577),               # Kamares (Paphos) -> nearest official Tala
    "kissonerga":(5012,8574),"anarita":(5653,8502),
    "germasogeia":(5459,4044),"yermasoyia":(5459,4044),"yermasogia":(5459,4044),
    "konia":(5030,8300),"chlorakas":(5568,8221),"chloraka":(5568,8221),
    "venus rock":(5835,8510),"mandria":(5199,8504),
    "polis":(5661,8820),"latchi":(5744,8830),
    "paphos":(5713,8041),"pafos":(5713,8041),
    "limassol":(5690,3601),                       # towers -> Limassol Marina/waterfront
}
def loc(town):
    t=(town or "").strip().lower()
    if t in LOC: return LOC[t]
    for k,v in LOC.items():
        if k in t or t in k: return v
    return (None,None)

def energy_from_text(txt):
    if not txt: return "90"
    m=re.search(r"\(([A-G]\+?)\)", txt)
    if not m:
        m=re.search(r"\b(A|B\+|B|C|D|E|F|G)\b", txt)
    if not m: return "90"
    g=m.group(1).upper()
    return {"A":"10","B+":"15","B":"20","C":"30","D":"40","E":"50","F":"60","G":"70"}.get(g,"90")

def clampbeds(b, apt=False):
    try: n=int(re.sub(r"[^0-9]","",str(b)))
    except: return None
    if apt: return str(min(n,6))
    return str(min(n,10))

recs=[]

# ---------------- ARISTO (villas -> 678 type 9) ----------------
root=ET.parse("aristo.xml").getroot()
for p in root.findall("property"):
    g=lambda t:(p.findtext(t) or "").strip()
    price=money(g("Price"))
    if not price or not(LO<=price<=HI): continue
    imgs=[im.text.strip() for im in p.findall("./gallery/image") if im.text and im.text.strip()]
    stage=g("Construction_Stage")
    beds=clampbeds(g("Bedrooms"))
    area=rint(g("Total_Covered_Areas")) or rint(g("Internal_Covered_Areas"))
    did,pc=loc(g("Area"))
    recs.append(dict(dev="Aristo",ref=g("Property_Reference") or g("Unit_Number"),
        rubric=678,typ="9",typlabel="Villa",beds=beds,
        baths=(None if g("Bathrooms") in("","N/A") else re.sub(r"[^0-9]","",g("Bathrooms")) or None),
        price=price,area=area,plot=rint(g("Plot_Size")),
        town=g("Area"),district=did,postcode=pc,
        cond=("10" if "key" in stage.lower() else "30"),
        energy=energy_from_text(g("Energy_Efficient_Content")),
        pool=(g("Swimming_Pool").lower()=="yes"),
        lat=g("Latitude"),lon=g("Longitude"),
        title=g("Title"),proj=g("Project"),desc=g("Description"),
        imgs=imgs,nimg=len(imgs),stage=stage))

# ---------------- LEPTOS ----------------
root=ET.parse("leptos.xml").getroot()
for p in root.findall("property"):
    g=lambda t:(p.findtext(t) or "").strip()
    price=money(g("price"))
    if not price or not(LO<=price<=HI): continue
    typ_s=g("type").lower()
    town=g("town")
    if town.strip().lower()=="paros": continue      # unmapped project-name town, skip
    did,pc=loc(town)
    imgs=[u.text.strip() for u in p.findall("./images/image/url") if u.text and u.text.strip()]
    area=rint(p.findtext("./sqm/covered_area"))
    is_apt="apartment" in typ_s or "penthouse" in typ_s
    beds=clampbeds(g("beds"), apt=is_apt)
    if is_apt:
        rub,tp,tl=3528,("8" if "penthouse" in typ_s and "apart" not in typ_s else "5"),"Apartment"
    elif "plot" in typ_s or "land" in typ_s:
        continue
    else:
        rub,tp,tl=678,"9","Villa"
    en=[f.text for f in p.findall("./features/feature") if f.text and re.search(r"energy",f.text,re.I)]
    recs.append(dict(dev="Leptos",ref=g("ref"),rubric=rub,typ=tp,typlabel=tl,beds=beds,
        baths=(re.sub(r"[^0-9]","",g("baths")) or None),price=price,area=area,plot=None,
        town=town,district=did,postcode=pc,cond="30",
        energy=(energy_from_text(en[0]) if en else "90"),
        pool=any("pool" in (f.text or "").lower() for f in p.findall("./features/feature")),
        lat=p.findtext("./location/latitude") or "",lon=p.findtext("./location/longitude") or "",
        title="",proj="",desc=(p.findtext("./desc/en") or ""),
        imgs=imgs,nimg=len(imgs),stage=""))

# ---------------- PAFILIA ----------------
root=ET.parse("pafilia.json").getroot()
for p in root.findall("./properties/property"):
    g=lambda t:(p.findtext(t) or "").strip()
    price=money(g("price"))
    if not price or not(LO<=price<=HI): continue
    ptype=g("propertyType").lower()
    is_apt="apart" in ptype
    town=g("suburb") or g("city")
    did,pc=loc(town)
    if did is None: did,pc=loc(g("city"))
    area=rint(p.findtext("./areas/totalCoveredArea")) or rint(p.findtext("./areas/buildingArea"))
    beds=clampbeds(g("bedrooms"), apt=is_apt)
    if is_apt: rub,tp,tl=3528,"5","Apartment"
    else: rub,tp,tl=678,"9","Villa"
    recs.append(dict(dev="Pafilia",ref=g("propertyname"),rubric=rub,typ=tp,typlabel=tl,beds=beds,
        baths=(re.sub(r"[^0-9]","",g("bathrooms")) or None),price=price,area=area,
        plot=rint(p.findtext("./areas/plotArea")),
        town=g("city")+" / "+g("suburb"),district=did,postcode=pc,cond="30",energy="90",
        pool=bool(g("pool")),lat=g("latitude"),lon=g("longitude"),
        title=g("propertyname"),proj=g("developmentRef"),
        desc="",imgs=[],nimg=0,stage=g("propertyStatus"),
        pafilia_id=p.get("id")))

json.dump(recs, open("normalized.json","w"), ensure_ascii=False, indent=1)
print("normalized:", {d:sum(1 for r in recs if r['dev']==d) for d in ['Aristo','Leptos','Pafilia']})
print("records with unmapped district:", [(r['dev'],r['ref'],r['town']) for r in recs if r['district'] is None][:20])
