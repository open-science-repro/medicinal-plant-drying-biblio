import sys, re, json, os, time, urllib.request, urllib.parse, pandas as pd
sys.path.insert(0, "skrip"); from oa_client import get
S = open("../01_kueri/kueri_suplemen_hhbk.md").read().split("```")[1].strip()
nt = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"<[^>]+>", "", str(s)).lower())
P = "suplemen_hhbk_scopus_mentah.json"
if not os.path.exists(P):
    E = []
    for st in range(0, 400, 25):
        u = "https://api.elsevier.com/content/search/scopus?" + urllib.parse.urlencode({"query": S, "count": 25, "start": st})
        r = urllib.request.urlopen(urllib.request.Request(u, headers={"X-ELS-APIKey": os.environ["SCOPUS_API_KEY"], "Accept": "application/json"}), timeout=60)
        j = json.load(r)["search-results"]; E += j["entry"]
        if len(E) >= int(j["opensearch:totalResults"]): break
        time.sleep(.4)
    json.dump(E, open(P, "w"))
E = json.load(open(P)); W = json.load(open("suplemen_hhbk_openalex_mentah.json"))
SEL = "id,doi,title,publication_year,type,language,is_retracted,cited_by_count,referenced_works,authorships,primary_location,abstract_inverted_index,keywords,indexed_in"
cl = lambda x: (x or "").lower().replace("https://doi.org/", "").strip()
byd = {cl(w["doi"]): w for w in W.values() if w.get("doi")}; byt = {nt(w["title"]): w for w in W.values()}
need = [cl(e.get("prism:doi")) for e in E if e.get("prism:doi") and cl(e["prism:doi"]) not in byd]
need = [x for x in need if "," not in x and "|" not in x]
extra = {}
for k in range(0, len(need), 40):
    for w in get("works", {"filter": "doi:" + "|".join(need[k:k+40]), "per-page": 100, "select": SEL})["results"]: extra[cl(w["doi"])] = w
def ab(w):
    ii = (w or {}).get("abstract_inverted_index") or {}; p = sorted((i, t) for t, v in ii.items() for i in v); return " ".join(t for _, t in p)
rows, used = [], set()
for e in E:
    doi = cl(e.get("prism:doi")); w = byd.get(doi) or extra.get(doi) or byt.get(nt(e["dc:title"]))
    if w is None:
        for c in get("works", {"search": re.sub(r"[^\w\s]", " ", e["dc:title"])[:200], "per-page": 5, "select": SEL})["results"]:
            if nt(c["title"]) == nt(e["dc:title"]): w = c; break
    if w: used.add(w["id"])
    rows.append(dict(EID=e["eid"], OAID=(w or {}).get("id", ""), DOI=doi or cl((w or {}).get("doi")), Title=e["dc:title"], Year=int(e["prism:coverDate"][:4]), Source=e.get("prism:publicationName"), Type=e.get("subtypeDescription"), asal="Scopus+OpenAlex" if w and w["id"] in W else "Scopus", w=w))
for i, w in W.items():
    if i in used: continue
    src = (w.get("primary_location") or {}).get("source") or {}
    rows.append(dict(EID="", OAID=i, DOI=cl(w.get("doi")), Title=w["title"], Year=w["publication_year"], Source=src.get("display_name"), Type=w["type"], asal="OpenAlex", w=w))
A = pd.DataFrame(rows)
A["Abstract"] = A.w.map(ab); A["Keywords"] = A.w.map(lambda w: "; ".join(k["display_name"] for k in (w or {}).get("keywords", []) or []))
A["retracted"] = A.w.map(lambda w: (w or {}).get("is_retracted", "")); A["nt"] = A.Title.map(nt)
A["sumber_di_scopus"] = A.w.map(lambda w: "")
m = pd.read_csv("scopus_ezra_20261211.csv"); oa = pd.read_csv("openalex_pelengkap.csv")
md, me, mt, mo = set(m.DOI.dropna().str.lower()), set(m.EID), set(m.Title.map(nt)), set(oa.oa_id.dropna())
flow = {"scopus": len(E), "openalex": len(W), "gabungan": len(A)}
wood = A.Title.str.contains(r"\b(?:wood|lumber|timber|logs?|veneer)\b", case=False); flow["kayu_di_judul_dibuang"] = int(wood.sum()); A = A[~wood]
d0 = A.duplicated("nt") | (A.DOI.ne("") & A.DOI.duplicated()); flow["duplikat_internal"] = int(d0.sum()); A = A[~d0]
dm = A.DOI.isin(md - {""}) | A.EID.isin(me) | A.nt.isin(mt) | A.OAID.isin(mo); flow["sudah_di_korpus_utama_536"] = int(dm.sum())
A[dm][["EID","OAID","DOI","Title","asal"]].to_csv("suplemen_hhbk_sudah_di_utama.csv", index=False)
A = A[~dm]; flow["baru_untuk_diskrining"] = len(A); flow["baru_per_asal"] = A.asal.value_counts().to_dict(); flow["tanpa_abstrak"] = int((A.Abstract == "").sum()); flow["retracted"] = int((A.retracted == True).sum())
A = A.reset_index(drop=True); A.insert(0, "no", [f"S{i+1:03d}" for i in range(len(A))])
json.dump({r.no: r.w for r in A.itertuples()}, open("suplemen_hhbk_oa_per_rekaman.json", "w"))
A.drop(columns=["w", "nt", "sumber_di_scopus"]).to_csv("suplemen_hhbk_rekaman.csv", index=False)
json.dump(flow, open("alur_suplemen.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(flow, indent=1))
