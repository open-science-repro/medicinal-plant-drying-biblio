"""Normalised reference keys.
Base key = first-author surname + year + first 4 title words (stopwords removed); DOI key when the reference carries one.
Within a base key, raw strings are sub-clustered on title words 5-8 (similarity >= 0.5) so that different papers with
formulaic openings ('Mathematical modelling of thin layer drying of ...') receive separate keys (_b, _c ...).
Scopus reference strings are primary; OpenAlex referenced_works fill records with no Scopus references and add
corpus-internal links by OpenAlex ID."""
import sys, re, json, difflib, unicodedata, pandas as pd
from collections import defaultdict
sys.path.insert(0, "skrip"); from oa_client import get
d = pd.read_csv("scopus_ezra_20261211.csv")
oa = pd.read_csv("openalex_pelengkap.csv")
STOP = set("a an the of on in and for by with to from at as its is are under using via into during".split())
def asc(s): return unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
def words(t): return [x for x in re.findall(r"[a-z0-9]+", asc(t)) if x not in STOP]
def surname(a):
    a = asc(a).strip()
    a = re.sub(r"\s+([a-z]\.(-?[a-z]\.)*\s*)+$", "", a)
    return re.sub(r"[^a-z]", "", a)
def base(sur, yr, title):
    w = words(title)
    if not sur or not yr or not w: return None
    return f"{sur}_{yr}_{''.join(w[:4])}"
def tail(title): return " ".join(words(title)[4:8])
def same_tail(a, b):
    # titles in Scopus reference strings are cut at the first comma, so a prefix counts as a match
    return (not a) or (not b) or a.startswith(b) or b.startswith(a) or difflib.SequenceMatcher(None, a, b).ratio() >= 0.5
def parse_ref(s):
    s = s.strip()
    ym = re.search(r"\((\d{4})\)\s*$", s); yr = ym.group(1) if ym else ""
    m = re.search(r"10\.\d{4,9}/\S+", s); doi = m.group(0).rstrip(".,;)").lower() if m else ""
    if ", " not in s: return "", yr, "", doi
    auth, rest = s.split(", ", 1)
    return surname(auth.split(";")[0]), yr, rest.split(", ")[0], doi

d["kunci"] = [base(surname(str(a).split(";")[0]), y, t) for a, y, t in zip(d.Authors, d.Year, d.Title)]
dup = d.kunci.duplicated(keep=False)
d.loc[dup, "kunci"] = [f"{k}_{''.join(words(t)[4:8])}" for k, t in zip(d.loc[dup, "kunci"], d.loc[dup, "Title"])]
d["base"] = [base(surname(str(a).split(";")[0]), y, t) for a, y, t in zip(d.Authors, d.Year, d.Title)]
d["t8"] = ["".join(words(t)[:8]) for t in d.Title]
d = d.merge(oa[["idx", "oa_id", "oa_referenced_works"]], left_index=True, right_on="idx", how="left").set_index("idx")
cand_by_base = defaultdict(list)
for i, r in d.iterrows(): cand_by_base[r.base].append(i)
by_year_t8 = {(str(r.Year), r.t8): i for i, r in d.iterrows() if len(r.t8) >= 20}
k_by_oa = {w: i for i, w in d.oa_id.dropna().items() if w}
doi_by = {str(x).lower(): i for i, x in d.DOI.dropna().items()}

raw = []; raw_strings = set()
for i, r in d.iterrows():
    if not isinstance(r.References, str): continue
    for p in re.split(r"(?<=\(\d{4}\));\s+", r.References):
        p = p.strip()
        if p: raw.append((i, p)); raw_strings.add(p)
# sub-cluster raw strings within each base key
clusters = defaultdict(list)   # base -> list of representative tails
def assign(bk, tl):
    reps = clusters[bk]
    for j, rep in enumerate(reps):
        if same_tail(rep, tl): return bk if j == 0 else f"{bk}_{chr(97 + j)}"
    reps.append(tl); j = len(reps) - 1
    return bk if j == 0 else f"{bk}_{chr(97 + j)}"
edges = []; rows = []; fallback_edges = []
for i, p in raw:
    sur, yr, title, doi = parse_ref(p)
    bk = base(sur, yr, title); tl = tail(title)
    tgt = None; via = ""
    if doi and doi in doi_by: tgt, via = doi_by[doi], "doi"
    elif bk and bk in cand_by_base:
        ok = [c for c in cand_by_base[bk] if same_tail(tail(d.at[c, "Title"]), tl)]
        if len(ok) == 1: tgt, via = ok[0], "kunci"
    if tgt is None and yr and (yr, "".join(words(title)[:8])) in by_year_t8:
        tgt, via = by_year_t8[(yr, "".join(words(title)[:8]))], "tahun+8kata"
    if tgt is not None:
        kk = d.at[tgt, "kunci"]
        if tgt != i:
            edges.append((i, tgt, "scopus", via))
    else:
        kk = ("doi:" + doi) if doi else (assign(bk, tl) if bk else "")
    rows.append({"idx": i, "sumber": "scopus", "rujukan_mentah": p, "kunci": kk, "internal_idx": "" if tgt is None else tgt})

need = set()
for i, r in d.iterrows():
    ws = [w for w in str(r.oa_referenced_works).split("|") if w.startswith("https")]
    for w in ws:
        if w in k_by_oa and k_by_oa[w] != i: edges.append((i, k_by_oa[w], "openalex", "oa_id"))
    if not isinstance(r.References, str): need.update(ws)
meta = {}; need = list(need)
for k in range(0, len(need), 50):
    ch = [w.rsplit("/", 1)[1] for w in need[k:k+50]]
    for w in get("works", {"filter": "openalex_id:" + "|".join(ch), "per-page": 100, "select": "id,doi,title,publication_year,authorships"})["results"]:
        a = (w.get("authorships") or [{}])[0].get("author", {}).get("display_name", "")
        meta[w["id"]] = (a.split()[-1] if a else "", w.get("publication_year"), w.get("title") or "", (w.get("doi") or "").replace("https://doi.org/", "").lower())
for i, r in d.iterrows():
    if isinstance(r.References, str): continue
    for w in [w for w in str(r.oa_referenced_works).split("|") if w.startswith("https")]:
        sur, yr, title, doi = meta.get(w, ("", "", "", ""))
        bk = base(surname(sur), yr, title)
        kk = d.at[k_by_oa[w], "kunci"] if w in k_by_oa else (("doi:" + doi) if doi else (assign(bk, tail(title)) if bk else w))
        rows.append({"idx": i, "sumber": "openalex", "rujukan_mentah": w, "kunci": kk, "internal_idx": k_by_oa.get(w, "")})

R = pd.DataFrame(rows); R.to_csv("rujukan_ternormalisasi.csv", index=False)
E = pd.DataFrame(edges, columns=["sitator_idx", "disitasi_idx", "sumber", "jalur"])
E["tahun_sitator"] = d.loc[E.sitator_idx, "Year"].values; E["tahun_disitasi"] = d.loc[E.disitasi_idx, "Year"].values
E.to_csv("sitasi_internal_mentah.csv", index=False)
d[["EID", "kunci"]].to_csv("kunci_rekaman_korpus.csv")
Eu = E.drop_duplicates(["sitator_idx", "disitasi_idx"])
sc = E[E.sumber == "scopus"].drop_duplicates(["sitator_idx", "disitasi_idx"])
stat = {"string_rujukan_mentah_unik": len(raw_strings), "kunci_ternormalisasi_unik_scopus": int(R[R.sumber == "scopus"].kunci.replace("", pd.NA).dropna().nunique()),
        "baris_rujukan_tanpa_kunci": int((R.kunci == "").sum()),
        "rekaman_tanpa_rujukan_scopus": int(d.References.isna().sum()), "rekaman_diisi_rujukan_openalex": int(R[R.sumber == "openalex"].idx.nunique()),
        "baris_rujukan_total": len(R), "tautan_internal_unik": len(Eu), "tautan_internal_scopus": len(sc),
        "tautan_internal_tambahan_openalex": len(Eu) - len(sc),
        "tautan_jalur_tahun+8kata_saja": int((sc.jalur == "tahun+8kata").sum()),
        "tautan_tahun_disitasi_lebih_baru": int((Eu.tahun_disitasi > Eu.tahun_sitator).sum()),
        "kunci_korpus_bentrok": int(d.kunci.duplicated().sum())}
json.dump(stat, open("statistik_kunci_rujukan.json", "w"), indent=1)
print(json.dumps(stat, indent=1))
ind = Eu.disitasi_idx.value_counts(); print("in-degree 150:", ind.get(150, 0), "521:", ind.get(521, 0), "122:", ind.get(122, 0), "124:", ind.get(124, 0))
print(Eu[Eu.tahun_disitasi > Eu.tahun_sitator].head(10).to_string())
