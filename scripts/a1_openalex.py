import sys, re, json, pandas as pd
sys.path.insert(0, "skrip"); from oa_client import get
d = pd.read_csv("scopus_ezra_20261211.csv")
def nt(s): return re.sub(r"[^a-z0-9]", "", str(s).lower())
SEL = "id,doi,title,display_name,publication_year,type,is_retracted,cited_by_count,referenced_works,referenced_works_count,authorships,primary_location,open_access"
out = {}
dois = d.DOI.dropna().str.lower().str.strip().tolist()
for k in range(0, len(dois), 50):
    ch = dois[k:k+50]
    r = get("works", {"filter": "doi:" + "|".join(ch), "per-page": 100, "select": SEL})
    for w in r["results"]:
        if w.get("doi"):
            out[w["doi"].lower().replace("https://doi.org/", "")] = w
print("DOI matched", sum(x in out for x in dois), "of", len(dois))
rows = []
for i, r in d.iterrows():
    w = None; route = ""
    if isinstance(r.DOI, str) and r.DOI.lower().strip() in out:
        w = out[r.DOI.lower().strip()]; route = "doi"
    else:
        q = re.sub(r"[^\w\s]", " ", r.Title)[:200]
        res = get("works", {"search": q, "per-page": 10, "select": SEL})["results"]
        for c in res:
            if nt(c.get("title")) == nt(r.Title) and c.get("publication_year") and abs(c["publication_year"] - int(r.Year)) <= 1:
                w = c; route = "judul_eksak"; break
    rows.append({"idx": i, "EID": r.EID, "oa_route": route,
                 "oa_id": (w or {}).get("id", ""), "oa_type": (w or {}).get("type", ""),
                 "oa_is_retracted": (w or {}).get("is_retracted", ""),
                 "oa_cited_by": (w or {}).get("cited_by_count", ""),
                 "oa_ref_n": len((w or {}).get("referenced_works") or []),
                 "oa_referenced_works": "|".join((w or {}).get("referenced_works") or []),
                 "oa_oa_status": ((w or {}).get("open_access") or {}).get("oa_status", "")})
o = pd.DataFrame(rows)
o.to_csv("openalex_pelengkap.csv", index=False)
print(o.oa_route.value_counts(dropna=False).to_dict())
print("retracted:", (o.oa_is_retracted == True).sum())
print("with OA refs:", (o.oa_ref_n > 0).sum())
