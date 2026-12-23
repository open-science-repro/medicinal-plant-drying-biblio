"""Cek 61 rekaman IDX langsung ke Scopus Search (DOI, lalu judul eksak)."""
import os, re, json, time, urllib.request, urllib.parse, difflib, pandas as pd
S = pd.read_csv("suplemen_hhbk_rekaman.csv"); D = pd.read_csv("keputusan_skrining_suplemen.csv"); N = D[(D.indeks.str.startswith("jurnal")) & (D.keputusan == "inklusi")].no
key = os.environ["SCOPUS_API_KEY"]
def q(s):
    for t in range(4):
        try:
            r = urllib.request.Request("https://api.elsevier.com/content/search/scopus?count=5&query=" + urllib.parse.quote(s), headers={"X-ELS-APIKey": key, "Accept": "application/json"})
            e = json.load(urllib.request.urlopen(r, timeout=60))["search-results"].get("entry", []); return [x for x in e if "eid" in x]
        except urllib.error.HTTPError as ex:
            if ex.code in (400, 404): return []
            err = ex.code; time.sleep(3)
        except Exception as ex: err = type(ex).__name__; time.sleep(3)
    return [{"galat": err}]
n = lambda s: re.sub(r"[^a-z0-9]", "", str(s).lower())
out = []
for r in S[S.no.isin(N)].itertuples():
    e, via = [], ""
    if isinstance(r.DOI, str): e = q(f"DOI({r.DOI})"); via = "DOI"
    if not [x for x in e if "eid" in x]:
        t = re.sub(r"[^\w\s-]", " ", r.Title); e = [x for x in q(f'TITLE("{" ".join(t.split()[:14])}")') if "galat" in x or difflib.SequenceMatcher(None, n(x.get("dc:title")), n(r.Title)).ratio() > .85]; via = "judul"
    x = e[0] if e else {}
    out.append((r.no, r.Title, "GALAT" if "galat" in x else "ya" if x else "tidak", via if x else "", x.get("eid", ""), x.get("prism:publicationName", ""), x.get("subtypeDescription", ""))); time.sleep(.3)
O = pd.DataFrame(out, columns="no judul di_scopus lewat eid jurnal jenis".split()); O.to_csv("cek_scopus_openalex_saja.csv", index=False)
print(O.di_scopus.value_counts().to_dict()); print(O[O.di_scopus != "tidak"].to_string(max_colwidth=70))
