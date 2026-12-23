import pandas as pd, json, re, time, urllib.request, urllib.parse, html, glob, os, sys
A = pd.read_csv("suplemen_hhbk_rekaman.csv"); A["asal_abstrak"] = A.Abstract.notna().map({True: "OpenAlex", False: ""})
A["Abstract"] = A.Abstract.astype(object)
need = A[A.Abstract.isna() & A.DOI.notna()]
def req(u, data=None):
    for t in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, data=data, headers={"Content-Type": "application/json", "User-Agent": "biblio-client/1.0"}), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(5 * (t + 1))
        except Exception: time.sleep(3)
ids = need.DOI.tolist()
r = req("https://api.semanticscholar.org/graph/v1/paper/batch?fields=title,abstract", json.dumps({"ids": ["DOI:" + x for x in ids]}).encode()) or []
for i, p in zip(need.index, r):
    if p and p.get("abstract"): A.at[i, "Abstract"] = p["abstract"]; A.at[i, "asal_abstrak"] = "SemanticScholar"
for i in A[A.Abstract.isna() & A.DOI.notna()].index:
    j = req("https://api.crossref.org/works/" + urllib.parse.quote(A.DOI[i]))
    a = (j or {}).get("message", {}).get("abstract")
    if a: A.at[i, "Abstract"] = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", a))).strip(); A.at[i, "asal_abstrak"] = "Crossref"
print(A.asal_abstrak.value_counts(dropna=False).to_dict())
sj = pd.read_csv(sys.argv[1], sep=None, engine="python", on_bad_lines="skip"); c = [x for x in sj.columns if x.lower().startswith("issn")][0]
I = set(x.strip().replace("-", "").zfill(8) for s in sj[c].astype(str) for x in s.split(","))
w = json.load(open("suplemen_hhbk_oa_per_rekaman.json"))
def iss(n):
    s = ((w.get(n) or {}).get("primary_location") or {}).get("source") or {}; return [x.replace("-", "") for x in s.get("issn") or []]
A["indeks_scopus"] = [("hasil_kueri_Scopus" if isinstance(r.EID, str) else "jurnal_di_daftar_Scopus/SJR" if any(x in I for x in iss(r.no)) else "tidak") for r in A.itertuples()]
print(A.indeks_scopus.value_counts().to_dict()); A.to_csv("suplemen_hhbk_rekaman.csv", index=False)
for r in A[(A.indeks_scopus.str.startswith("jurnal"))].itertuples(): print(r.no, r.Title[:80], "|", r.Source)
