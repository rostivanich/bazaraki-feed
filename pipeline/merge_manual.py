import json, re
from xml.sax.saxutils import escape as _esc

REPO="/Users/egor/Desktop/Bazaraki-Cyprus/bazaraki-feed-repo"
manual=json.load(open("manual_all.json"))

def esc(s):
    return _esc(str(s), {'"':"&quot;","'":"&apos;"})

def clean_title(t):
    t=re.sub(r"\bfor sale\b","",t,flags=re.I)
    t=re.sub(r"\b(to|for) rent\b","",t,flags=re.I)
    t=re.sub(r"\bfor rent\b","",t,flags=re.I)
    t=re.sub(r"\s{2,}"," ",t).strip(" -,–")
    return t[:70].strip() or "Property"

SKIP_ATTRS={"square-meter-price","geo"}
def attrs_xml(a):
    out=[]
    for k,v in a.items():
        if k in SKIP_ATTRS: continue
        if isinstance(v,list):
            if not v: continue
            v=",".join(str(x) for x in v)
        if v is None or v=="": continue
        out.append(f"      <{k}>{esc(v)}</{k}>")
    return out

def build_item(r):
    L=["  <list-item>"]
    L.append(f"    <external_id>oie-{r['id']}</external_id>")
    imgs=[u for u in r.get("imgs",[]) if u][:24]
    if imgs:
        L.append("    <images>")
        for u in imgs: L.append(f"      <list-item>{esc(u)}</list-item>")
        L.append("    </images>")
    else:
        L.append("    <images></images>")
    L.append("    <status>active</status>")
    L.append(f"    <rubric>{r['rubric']}</rubric>")
    L.append(f"    <district>{r['district']}</district>")
    L.append(f"    <price>{float(r['price']):.2f}</price>")
    L.append(f"    <title>{esc(clean_title(r['title']))}</title>")
    desc=(r.get('desc') or clean_title(r['title']))[:10000]
    L.append(f"    <description>{esc(desc)}</description>")
    L.append("    <phone_hide>0</phone_hide>")
    L.append(f"    <negotiable_price>{r.get('neg',0)}</negotiable_price>")
    L.append(f"    <exchange>{r.get('exch',0)}</exchange>")
    if r.get("wa"): L.append(f"    <whatsapp>{esc(r['wa'])}</whatsapp>")
    L.append("    <attrs>")
    L+=attrs_xml(r.get("attrs",{}))
    L.append("    </attrs>")
    if r.get("lat") and r.get("lon"):
        L.append(f"    <geometry><latitude>{esc(r['lat'])}</latitude><longitude>{esc(r['lon'])}</longitude></geometry>")
    else:
        L.append("    <geometry></geometry>")
    L.append("  </list-item>")
    return "\n".join(L)

manual_xml="\n".join(build_item(r) for r in manual)

# splice into existing feed (keep our 14 verbatim), before </root>
src=open(f"{REPO}/bazaraki.xml",encoding="utf-8").read()
assert "</root>" in src
merged=src.replace("</root>", manual_xml+"\n</root>")
open(f"{REPO}/bazaraki.xml","w",encoding="utf-8").write(merged)

# validate
import xml.etree.ElementTree as ET
root=ET.parse(f"{REPO}/bazaraki.xml").getroot()
items=root.findall("list-item")
ext=[it.findtext("external_id") for it in items]
assert len(ext)==len(set(ext)), "duplicate external_id!"
for it in items:
    for req in ["external_id","status","rubric","district","price","title","description"]:
        assert (it.findtext(req) or "").strip(), ("missing "+req+" in "+it.findtext("external_id"))
    t=it.findtext("title"); assert len(t)<=70, ("title>70: "+t)
    assert it.find("attrs") is not None and len(it.find("attrs"))>0
print(f"MERGED OK: {len(items)} ads total ({len(items)-len(manual)} ours + {len(manual)} manual)")
from collections import Counter
print("rubrics:", dict(Counter(int(it.findtext('rubric')) for it in items)))
print("title stop-word check (should be empty):",
      [it.findtext('title') for it in items if re.search(r'for sale|to rent|for rent', it.findtext('title') or '', re.I)])
