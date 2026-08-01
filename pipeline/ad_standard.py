"""One Island Estates — unified bazaraki ad standard.

Every ad (developer picks AND own listings) is emitted through build_item() so they share
one house style:
  * title:  "<N> bedroom <Type> in <Town>[ with private pool]"  — exact town, NO complex/developer name
  * description: generic spec block from structured data only (so a project/developer name can never
    leak), ending with the agency line + the A.P ONE ISLAND ESTATES signature.
Feed a `rec` dict (see build_feed in generate.py). `attrs_out` is emitted verbatim.
"""
import re
from xml.sax.saxutils import escape as _esc

AGENCY_LINE = "Presented by our agency. Contact us for viewings, floor plans and full price list."
SIGNATURE   = "A.P ONE ISLAND ESTATES\nReg. 1216 | Lic 627"

COND = {"10":"Brand new, ready to move in","20":"Resale","30":"Currently under construction"}
ENE  = {"10":"A","15":"B+","20":"B","30":"C","40":"D","50":"E","60":"F","70":"G","90":"rating in progress","80":"N/A"}
PARK = {"1":"Covered parking","2":"Uncovered parking"}
FURN = {"1":"Fully furnished","2":"Semi-furnished","3":"Unfurnished","4":"Appliances only"}
MUST = {"1":"Private swimming pool","2":"Garden","4":"Elevator","5":"Alarm","6":"Fireplace",
        "7":"Balcony","8":"Playroom","9":"Attic / loft","10":"Storage room"}

def esc(s): return _esc(str(s), {'"':"&quot;","'":"&apos;"})

def clean_town(name):
    """District-name -> clean exact town, stripping developer/brand area names."""
    if not name: return "Cyprus"
    n=re.sub(r"\bVenus Rock\b","",name)
    n=re.sub(r"\bAphrodite hills\b","",n,flags=re.I)
    n=re.sub(r"\bTourist Area\b","",n,flags=re.I)
    n=n.replace("Kouklia Pafou","Kouklia").replace("Mandria Pafou","Mandria")
    n=n.replace("Livadia Larnakas","Livadia").replace("Chlorakas","Chloraka")
    n=n.replace("Venus Rock","Kouklia").replace("Kamares Village","Tala")
    n=re.sub(r"\s{2,}"," ",n).strip(" -,")
    return n or "Cyprus"

def type_word(rubric, typ):
    if int(rubric)==678:
        return {"1":"Detached house","2":"Semi-detached house","7":"Maisonette","9":"Villa"}.get(str(typ),"House")
    if int(rubric) in (3528,3529):
        return {"5":"Apartment","8":"Penthouse"}.get(str(typ),"Apartment")
    if int(rubric)==2405:
        return "Commercial property"
    return "Property"

def beds_word(beds):
    b="" if beds is None else str(beds)
    if b in ("","None"): return None
    return "studio" if b=="0" else f"{b}-bedroom"

def std_title(rec):
    tw=type_word(rec["rubric"],rec.get("typ")); town=rec["town"]
    if int(rec["rubric"])==2405:
        t=f"{tw} in {town}"
    else:
        bw=beds_word(rec.get("beds"))
        head = "Studio" if bw=="studio" else (bw.replace("-bedroom"," bedroom") if bw else "")
        t=f"{head} {tw} in {town}".strip()
        if rec.get("pool") and int(rec["rubric"])==678:
            t+=" with private pool"
    t=re.sub(r"\s{2,}"," ",t)
    return re.sub(r"[\s\-,(]+$","",t[:70]).strip()

def std_description(rec):
    tw=type_word(rec["rubric"],rec.get("typ"))
    bw=beds_word(rec.get("beds"))
    town=rec["town"]
    lead_beds=(bw+" ") if bw else ""
    lead=(f"An exclusive {lead_beds}{tw.lower()} in {town}, Cyprus, a modern high-specification "
          f"property ideal for both comfortable living and investment.")
    feat=["Key features:"]
    l1=f"- {tw}"
    if bw: l1+=f", {bw}"
    if rec.get("baths"): l1+=f", {rec['baths']} bathrooms"
    feat.append(l1)
    if rec.get("area"): feat.append(f"- Covered area approx. {rec['area']} m²")
    if int(rec["rubric"])==678 and rec.get("plot"): feat.append(f"- Plot approx. {rec['plot']} m²")
    am=[MUST[str(x)] for x in (rec.get("musthaves") or []) if str(x) in MUST]
    if rec.get("pool") and "Private swimming pool" not in am: am.insert(0,"Private swimming pool")
    if str(rec.get("parking")) in PARK: am.append(PARK[str(rec["parking"])])
    if str(rec.get("furnishing")) in FURN: am.append(FURN[str(rec["furnishing"])])
    for a in am: feat.append(f"- {a}")
    feat.append(f"- Location: {town}, Cyprus")
    if str(rec.get("condition")) in COND: feat.append(f"- {COND[str(rec['condition'])]}")
    if str(rec.get("energy")) in ENE: feat.append(f"- Energy efficiency: {ENE[str(rec['energy'])]}")
    return esc("\n\n".join([lead, "\n".join(feat), AGENCY_LINE, SIGNATURE]))

def build_item(rec):
    L=["  <list-item>"]
    L.append(f"    <external_id>{esc(rec['external_id'])}</external_id>")
    imgs=[u for u in (rec.get("imgs") or []) if u][:24]
    if imgs:
        L.append("    <images>")
        for u in imgs: L.append(f"      <list-item>{esc(u)}</list-item>")
        L.append("    </images>")
    else:
        L.append("    <images></images>")
    L.append("    <status>active</status>")
    L.append(f"    <rubric>{int(rec['rubric'])}</rubric>")
    L.append(f"    <district>{rec['district']}</district>")
    L.append(f"    <price>{float(rec['price']):.2f}</price>")
    L.append(f"    <title>{esc(std_title(rec))}</title>")
    L.append(f"    <description>{std_description(rec)}</description>")
    L.append("    <phone_hide>0</phone_hide>")
    L.append(f"    <negotiable_price>{rec.get('neg',0) or 0}</negotiable_price>")
    L.append(f"    <exchange>{rec.get('exch',0) or 0}</exchange>")
    if rec.get("whatsapp"): L.append(f"    <whatsapp>{esc(rec['whatsapp'])}</whatsapp>")
    L.append("    <attrs>")
    for k,v in (rec.get("attrs_out") or {}).items():
        if k=="square-meter-price": continue
        if isinstance(v,list): v=",".join(str(x) for x in v)
        if v in (None,""): continue
        L.append(f"      <{k}>{esc(v)}</{k}>")
    L.append("    </attrs>")
    if rec.get("lat") and rec.get("lon"):
        L.append(f"    <geometry><latitude>{esc(rec['lat'])}</latitude><longitude>{esc(rec['lon'])}</longitude></geometry>")
    else:
        L.append("    <geometry></geometry>")
    L.append("  </list-item>")
    return "\n".join(L)
