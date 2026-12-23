"""Label HHBK/obat untuk 492 + suplemen, lalu satu berkas korpus gabungan dan rujukan tergabung."""
import sys, re, json, pandas as pd
sys.path.insert(0, "skrip")
src = open("skrip/a2_kunci_rujukan.py").read()
import difflib, unicodedata
pre = src[src.index("STOP = set"):src.index('d["kunci"] =')]
exec(pre)
from collections import defaultdict
from oa_client import get
C = pd.read_csv("korpus_final_ezra_20261211.csv", low_memory=False)
S = pd.read_csv("keputusan_skrining_suplemen.csv"); AJ = pd.read_csv("skrining_pengode2/ajudikasi_suplemen.csv").set_index("no")
I = S[S.no.map(AJ.putusan) == "masuk"].copy(); assert len(C) == 492 and len(I) == 118, (len(C), len(I))
# empat rekaman tambahan hasil ajudikasi dan 17 label H1/H2 yang berbeda antarpengode (aturan: kueri_suplemen_hhbk.md)
TAMBAH = {"S023": ("Momordica charantia liar (pungut liar)", "H1", 1), "S068": ("Hevea, lateks alam", "H1", 0), "S158": ("bambu, buluh", "H1", 0), "S245": ("Lactuca liar (pungut liar)", "H1", 0)}
I["obat"] = I.obat.astype(object); I["spesies"] = I.spesies.astype(object); I["hhbk"] = I.hhbk.astype(object)
for k, v in TAMBAH.items():
    for c, x in zip(("spesies", "hhbk", "obat"), v): I.loc[I.no == k, c] = x
I.loc[I.spesies == "Tilia", "hhbk"] = "H1"
X = I[I.no.map(AJ.label_HHBK) != I.hhbk].copy(); X0 = AJ[(AJ.putusan == "masuk") & AJ.hhbk.notna() & (AJ.label_HHBK != "bukan") & (AJ.label_HHBK != AJ.hhbk)]; assert len(X0) == 17
alasan = {"Crataegus": ("H2", "Aturan H2: judul dan abstrak tidak menyatakan asal hutan atau pungutan liar; spesies juga dibudidayakan"), "Tilia": ("H1", "Aturan H1: daun (bagian nonkayu) dari spesies pohon hutan"), "Terminalia arjuna, kulit batang": ("H1", "Aturan H1: kulit batang dari spesies pohon hutan")}
pd.DataFrame([(n, r.Judul, r.hhbk, r.label_HHBK, *alasan[r.spesies]) for n, r in X0.iterrows()], columns="no judul pengode1 pengode2 putusan_label alasan".split()).to_csv("label_hhbk_beda_pengode.csv", index=False); print("label beda", len(X0))
A = pd.read_csv("suplemen_hhbk_rekaman.csv").set_index("no"); OA = json.load(open("suplemen_hhbk_oa_per_rekaman.json"))
H = [("Moringa", r"moringa|drumstick lea", "H2"), ("Azadirachta", r"\bneem\b|azadirachta", "H2"), ("Laurus", r"bay lea(f|ves)|laurus nobilis|\blaurel\b", "H2"),
     ("Cinnamomum", r"cinnamon|cinnamomum", "H2"), ("Annona muricata", r"annona muricata", "H2"), ("Xymalos", r"xymalos", "H1"),
     ("Eucalyptus", r"eucalypt", "H1"), ("Juniperus", r"juniper", "H1")]
rows = []
for r in C.itertuples():
    t = r.Title.lower(); full = t + " " + str(r.Abstract).lower()
    ht = [(s, h) for s, p, h in H if re.search(p, t)]; ha = [(s, h) for s, p, h in H if re.search(p, full)]
    rows.append((r.idx, "; ".join(s for s, _ in ht), min([h for _, h in ht], default=""), "; ".join(s for s, _ in ha if (s, _) not in ht)))
# spesies HHBK yang dikeringkan menurut abstrak (abstrak dibaca), judul tidak menyebutnya
ABS = {205: ("Azadirachta", "H2"), 243: ("Azadirachta; Laurus", "H2"), 279: ("Azadirachta", "H2"), 374: ("Moringa", "H2")}
rows = [(i, *ABS[i], "") if i in ABS else (i, a, b, c) for i, a, b, c in rows]
L = pd.DataFrame(rows, columns=["idx", "hhbk_spesies", "hhbk", "hhbk_hanya_di_abstrak"]); C = C.merge(L, on="idx")
C["label"] = ["keduanya" if h else "obat/aromatik" for h in C.hhbk]
print("utama", C.label.value_counts().to_dict(), C.hhbk.value_counts().to_dict())
print(C[C.hhbk != ""].hhbk_spesies.value_counts().to_dict())
print("hanya abstrak:"); [print("  ", r.idx, r.hhbk_hanya_di_abstrak, "|", r.Title[:90]) for r in C[C.hhbk_hanya_di_abstrak != ""].itertuples()]
C["asal_korpus"] = "utama"; C["id"] = ["M%03d" % i for i in C.idx]
out = []
for r in I.itertuples():
    w = OA.get(r.no) or {}; au = w.get("authorships") or []
    out.append(dict(id=r.no, Title=r.Judul, Year=r.Tahun, DOI=r.DOI, EID=r.EID, Abstract=A.at[r.no, "Abstract"], oa_id=w.get("id"), asal_korpus="suplemen", hhbk_spesies=r.spesies,
        hhbk="" if r.hhbk == "bukan" else r.hhbk, label=("keduanya" if r.obat in (1, "1", 1.0) else "HHBK") if r.hhbk != "bukan" else "obat/aromatik", Authors="; ".join(a["author"]["display_name"] for a in au),
        **{"Source title": r.Sumber, "Cited by": w.get("cited_by_count"), "Document Type": "Review" if A.at[r.no, "Type"] in ("review", "re", "Review") else "Article"},
        negara="; ".join(sorted({c for a in au for c in a.get("countries") or []}))))
G = pd.concat([C, pd.DataFrame(out)], ignore_index=True)
# referensi suplemen ke kunci yang sama
R = pd.read_csv("rujukan_ternormalisasi.csv", dtype=str, keep_default_na=False); R = R[R.idx.astype(int).isin(C.idx)]
reps = defaultdict(list)
for k, raw, sr in zip(R.kunci, R.rujukan_mentah, R.sumber):
    if sr == "scopus" and not k.startswith("doi:"):
        sur, yr, ti, doi = parse_ref(raw); b = base(sur, yr, ti)
        if b: reps[b].append((k, tail(ti)))
doi2k = {}
for k, raw in zip(R.kunci, R.rujukan_mentah):
    m = re.search(r"10\.\d{4,9}/\S+", raw)
    if m: doi2k[m.group(0).rstrip(".,;)").lower()] = k
kcor = {}; bycor = defaultdict(list)
d = pd.read_csv("scopus_ezra_20261211.csv"); K = pd.read_csv("kunci_rekaman_korpus.csv").set_index("idx").kunci
for i, r in d.iterrows():
    if i in set(C.idx): bycor[base(surname(str(r.Authors).split(";")[0]), r.Year, r.Title)].append((K[i], tail(r.Title), "M%03d" % i))
for r in I.itertuples():
    w = OA.get(r.no) or {}; au = w.get("authorships") or [{}]; nm = (au[0].get("author") or {}).get("display_name", "") if au else ""
    b = base(surname(nm.split()[-1]) if nm else "", r.Tahun, r.Judul)
    if b: bycor[b].append(("SUP_" + b, tail(r.Judul), r.no))
need = sorted({x for r in I.no for x in (OA.get(r) or {}).get("referenced_works") or []}); meta = {}
for k in range(0, len(need), 50):
    for w in get("works", {"filter": "openalex_id:" + "|".join(x.rsplit("/", 1)[1] for x in need[k:k+50]), "per-page": 100, "select": "id,doi,title,publication_year,authorships"})["results"]:
        a = ((w.get("authorships") or [{}])[0].get("author") or {}).get("display_name") or ""
        meta[w["id"]] = (a.split()[-1] if a else "", w.get("publication_year"), w.get("title") or "", (w.get("doi") or "").replace("https://doi.org/", "").lower())
oaid = {x: i for x, i in zip(G.oa_id, G.id) if isinstance(x, str)}
def key(w):
    if w in oaid: i = oaid[w]; return ("rek:" + i), i
    sur, yr, ti, doi = meta.get(w, ("", "", "", "")); b = base(surname(sur), yr, ti); tl = tail(ti)
    for k, t, i in bycor.get(b, []):
        if same_tail(t, tl): return "rek:" + i, i
    if doi and doi in doi2k: return doi2k[doi], ""
    for k, t in reps.get(b, []):
        if same_tail(t, tl): return k, ""
    return (b or w), ""
idk = {K[i]: "M%03d" % i for i in C.idx}; rr = []; hit = 0
for r in R.itertuples(): 
    if r.kunci: rr.append(("M%03d" % int(r.idx), idk.get(r.kunci) and "rek:" + idk[r.kunci] or r.kunci, "utama"))
# rujukan utama ke rekaman suplemen
supb = {b: v for b, v in bycor.items()}
for j, (p, k, s) in enumerate(rr):
    if k.startswith("rek:") or k.startswith("doi:"): continue
    b = re.sub(r"_[a-z]$", "", k)
    for kk, t, i in bycor.get(b, []):
        if i.startswith("S") and any(same_tail(t, t2) for k2, t2 in reps.get(b, []) if k2 == k): rr[j] = (p, "rek:" + i, s)
main_keys = {k for _, k, _ in rr}
for no in I.no:
    for w in (OA.get(no) or {}).get("referenced_works") or []:
        k, i = key(w); rr.append((no, k, "suplemen"))
RR = pd.DataFrame(rr, columns=["id", "ref", "asal"]).drop_duplicates(["id", "ref"])
RR = RR[RR.ref != "rek:" + RR.id]; RR.to_csv("rujukan_gabungan.csv", index=False)
sx = RR[RR.asal == "suplemen"]; print("rujukan suplemen", len(sx), "unik", sx.ref.nunique(), "kunci yang juga dirujuk utama", sx.ref.drop_duplicates().isin(main_keys).sum())
# tautan internal: utama-utama dari Tahap A, sisanya dari kunci/ID
E = pd.read_csv("sitasi_internal_mentah.csv"); s = set(C.idx); e = {("M%03d" % a, "M%03d" % b) for a, b in zip(E.sitator_idx, E.disitasi_idx) if a in s and b in s}
n0 = len(e); e |= {(a, b[4:]) for a, b in zip(RR.id, RR.ref) if b.startswith("rek:")}
for no, w in zip(G.id, G.oa_id): pass
P = pd.read_csv("openalex_pelengkap.csv").set_index("idx").oa_referenced_works
for i in C.idx:
    for w in str(P.get(i)).split("|"):
        if w in oaid and oaid[w] != "M%03d" % i: e.add(("M%03d" % i, oaid[w]))
Y = G.set_index("id").Year.astype(int); E2 = pd.DataFrame(sorted(e), columns=["sitator", "disitasi"]); E2["ts"] = E2.sitator.map(Y); E2["td"] = E2.disitasi.map(Y); E2.to_csv("sitasi_internal_gabungan.csv", index=False)
print("tautan utama Tahap A", n0, "| gabungan", len(E2), "| menyentuh suplemen", int((E2.sitator.str.startswith("S") | E2.disitasi.str.startswith("S")).sum()), "| tahun terbalik", int((E2.td > E2.ts).sum()))
G.to_csv("korpus_kanonis_610_20261213.csv", index=False); print(len(G), G.groupby("asal_korpus").label.value_counts().to_dict(), G.hhbk.value_counts().to_dict())
assert len(G) == 610 and G.id.is_unique
G["objek_bahan"] = G.hhbk_spesies.fillna("").str.contains("buluh|gabus|Hevea")
G["hhbk_ketat"] = G.hhbk_spesies.fillna("").str.contains(r"bambu|gabus|jamur liar|pungut liar|murbei|Aquilaria|Hevea")
cby = P.index.size and pd.read_csv("openalex_pelengkap.csv").set_index("idx").oa_cited_by
G["sitasi_openalex"] = [cby.get(int(i[1:])) if i[0] == "M" else c for i, c in zip(G.id, G["Cited by"])]
G.to_csv("korpus_kanonis_610_20261213.csv", index=False)
print("objek bahan", G.objek_bahan.sum(), "HHBK ketat", G.hhbk_ketat.sum(), "ketat bukan bahan", (G.hhbk_ketat & ~G.objek_bahan).sum())

f = json.load(open("alur_korpus.json")); v = json.load(open("_versi_sementara/alur_suplemen.json")); kk = AJ[AJ.putusan == "keluar"].kode_putusan.value_counts().to_dict()
T = dict(kueri_utama=dict(scopus=536, diskrining=536, dikeluarkan=f["dikeluarkan_per_alasan"], masuk=492),
  kueri_suplemen=dict(scopus=v["scopus"], openalex=v["openalex"], unik_gabungan=v["gabungan"], dibuang_judul_kayu=v["kayu_di_judul_dibuang"], sudah_di_536=v["sudah_di_korpus_utama_536"], baru=v["baru_untuk_diskrining"], jurnal_di_luar_scopus=v["jurnal_tidak_terindeks_dikeluarkan"], diskrining=237, dikeluarkan=kk, masuk=118), korpus_final=610,
  jenis=G["Document Type"].value_counts().to_dict(), label=G.label.value_counts().to_dict(), hhbk={k: g.hhbk.value_counts().to_dict() for k, g in G.groupby("asal_korpus")})
assert 536 - sum(f["dikeluarkan_per_alasan"].values()) == 492 and 237 - sum(kk.values()) == 118 and v["gabungan"] - v["kayu_di_judul_dibuang"] - v["sudah_di_korpus_utama_536"] == v["baru_untuk_diskrining"] == 298
json.dump(T, open("alur_terpadu_610.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(T, ensure_ascii=False))
