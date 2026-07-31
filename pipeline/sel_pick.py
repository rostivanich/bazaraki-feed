import json
recs=json.load(open("normalized.json"))

def valid(r):
    return r["area"] and r["beds"] is not None and r["district"]

def liq_score(r):
    s=0.0
    s+=min(r["nimg"],20)*0.5           # more photos = better ad
    if r["cond"]=="10": s+=3           # key ready / brand new
    if r["pool"]: s+=1
    # liquid configs: villas best at 3 beds, apts best at 1-2
    b=int(r["beds"]) if str(r["beds"]).isdigit() else 3
    if r["rubric"]==678: s+= 2 if b==3 else (1 if b in(2,4) else 0)
    else: s+= 2 if b in(1,2) else (1 if b in(0,3) else 0)
    return s

TOWNCAP=2  # max objects per town in one developer's set
def town_ok(r,picks):
    return sum(1 for x in picks if x["town"]==r["town"])<TOWNCAP

def pick5(dev):
    cand=[r for r in recs if r["dev"]==dev and valid(r)]
    cand.sort(key=lambda r:r["price"])
    lo,hi=cand[0]["price"],cand[-1]["price"]
    picks=[]
    for i in range(5):
        a=lo+(hi-lo)*i/5; b=lo+(hi-lo)*(i+1)/5
        band=[r for r in cand if ((a<=r["price"]<b) or (i==4 and r["price"]==hi)) and r not in picks]
        band=[r for r in band if town_ok(r,picks)] or [r for r in band]
        band.sort(key=lambda r:(-liq_score(r), r["price"]))
        chosen=next((r for r in band if r not in picks), None)
        if chosen: picks.append(chosen)
    # fill any gaps respecting town cap first
    if len(picks)<5:
        for r in sorted(cand,key=lambda r:-liq_score(r)):
            if r not in picks and town_ok(r,picks): picks.append(r)
            if len(picks)==5: break
    if len(picks)<5:
        for r in cand:
            if r not in picks: picks.append(r)
            if len(picks)==5: break
    return sorted(picks,key=lambda r:r["price"])

sel={}
for dev in ["Aristo","Leptos","Pafilia"]:
    sel[dev]=pick5(dev)

json.dump(sel, open("selection.json","w"), ensure_ascii=False, indent=1)

for dev,lst in sel.items():
    print(f"\n===== {dev} =====")
    for r in lst:
        cond={"10":"Brand new","20":"Resale","30":"Under constr."}[r["cond"]]
        print(f"  €{r['price']:>10,.0f} | {r['typlabel']:9} {r['beds']}bd"
              f"{('/'+r['baths']+'ba') if r['baths'] else '':6} | {r['area']}m2 "
              f"| {r['town'][:18]:18} (distr {r['district']}) | {cond:13} | "
              f"E:{r['energy']} | img:{r['nimg']:>2} | {r['ref']}")
