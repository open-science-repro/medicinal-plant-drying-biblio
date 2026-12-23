"""(1) sumber rujukan Scopus vs OpenAlex; (2) O/E tanpa pasangan sespesies; (3) arah sitasi dan jurnal; (4) tumpang tindih tema per periode."""
import sys; sys.path.insert(0, "skrip"); from inti import *
G, R, C = muat("utama"); O = {}; rng = np.random.default_rng(11)
P = pd.read_csv("../02_korpus/openalex_pelengkap.csv").set_index("idx").oa_referenced_works; rd = json.load(open("../02_korpus/suplemen_hhbk_oa_per_rekaman.json"))
GG, RG, _ = muat("gabungan")
def oaref(ids): return pd.DataFrame([(i, w) for i in ids for w in ((str(P.get(int(i[1:]))).split("|") if i[0] == "M" else (rd.get(i) or {}).get("referenced_works") or [])) if str(w).startswith("http")], columns=["id", "ref"])
def klus(G, R): B, _ = matriks(G, R); g = raksasa(kopling(B)); m, s = leiden(g, 1.0, 30); return dict(zip(G.id.iloc[g.vs["i"]], m)), s, B
ms, s1, Bs = klus(G, R); ro = oaref(G.id); mo, s2, Bo = klus(G, ro); sama = [i for i in ms if i in mo]
n = pd.DataFrame({"s": R.groupby("id").ref.nunique(), "o": ro.groupby("id").ref.nunique()}).dropna()
def cosv(B): W = B @ B.T; d = np.sqrt(np.maximum(B.sum(1), 1)); return np.asarray(W.todense()) / np.asarray(d) / np.asarray(d).T
both = G.id.isin(n.index).to_numpy(); iu = np.triu_indices(both.sum(), 1); cs, co = cosv(Bs)[np.ix_(both, both)][iu], cosv(Bo)[np.ix_(both, both)][iu]
O["sumber_rujukan"] = dict(rekaman_dua_sumber=len(n), median_rujukan_scopus=float(n.s.median()), median_rujukan_openalex=float(n.o.median()), rasio_median=round(float((n.o / n.s).median()), 2), korelasi_spearman_kopling=round(float(pd.Series(cs).corr(pd.Series(co), method="spearman")), 3), korelasi_pearson=round(float(np.corrcoef(cs, co)[0, 1]), 3), ari_leiden_scopus_vs_openalex=round(ARI([ms[i] for i in sama], [mo[i] for i in sama]), 3), n=len(sama))
mg, _, _ = klus(GG, RG); mgo, _, _ = klus(GG, oaref(GG.id)); z = [i for i in mg if i in mgo]; O["gabungan_campuran_vs_openalex_murni_ari"] = round(ARI([mg[i] for i in z], [mgo[i] for i in z]), 3)
h = GG.set_index("id"); sup = h.index[h.asal_korpus == "suplemen"]
for nm, m in (("campuran", mg), ("openalex", mgo)):
    s = pd.Series(m); t = pd.DataFrame({"k": s, "h": s.index.isin(h.index[h.hhbk.notna()]), "kt": s.index.isin(h.index[h.hhbk_ketat])}).groupby("k").agg(n=("h", "size"), hhbk=("h", "sum"), ketat=("kt", "sum")); O["letak_hhbk_" + nm] = t.to_dict("index")
from spesies import deteksi; sp_ = [deteksi(t, x)[0] for t, x in zip(G.Title, G.Abstract)]
L = G.tema.map({"kinetika": 0, "energi": 1, "mutu": 2}).fillna(3).astype(int).to_numpy(); Y = G.Year.astype(int).to_numpy(); ix = {x: i for i, x in enumerate(G.id)}; C = C[C.td <= C.ts]
s = C.sitator.map(ix).to_numpy(); d = C.disitasi.map(ix).to_numpy(); m = len(s); N = ["kinetika", "energi", "mutu"]; J = G["Source title"].str.lower().to_numpy()
beda = np.array([[not (a & b) for b in sp_] for a in sp_]); O["sitasi_sespesies_%"] = round(100 * float(np.mean([not beda[a, b] for a, b in zip(s, d)])), 1)
def tb(dd, mode):
    M = np.zeros((4, 4)); k = beda[s, dd] if mode == "beda_spesies" else (J[s] != J[dd]) if mode == "beda_jurnal" else np.ones(m, bool); np.add.at(M, (L[s[k]], L[dd[k]]), 1); return M
dd = d.copy(); ada = set(zip(s, dd)); nul = {k: [] for k in ("arah", "beda_jurnal")}
def tukar(n):
    for i, j in rng.integers(0, m, (n, 2)):
        a, b, c, e = s[i], dd[i], s[j], dd[j]
        if b == e or a == e or c == b or Y[e] > Y[a] or Y[b] > Y[c] or (a, e) in ada or (c, b) in ada: continue
        ada.difference_update([(a, b), (c, e)]); ada.update([(a, e), (c, b)]); dd[i], dd[j] = e, b
tukar(40 * m)
for _ in range(500):
    tukar(5 * m)
    for k in nul: nul[k].append(tb(dd, k))
for k in nul:
    X = np.array(nul[k]); ob = tb(d, k)
    if k != "arah": X = X + X.transpose(0, 2, 1); ob = ob + ob.T
    O["OE_" + k] = {f"{N[a]}{'->' if k == 'arah' else '-'}{N[b]}": dict(teramati=float(ob[a, b]), OE=round(float(ob[a, b] / X[:, a, b].mean()), 3), nol95=[round(float(q / X[:, a, b].mean()), 3) for q in np.percentile(X[:, a, b], [2.5, 97.5])]) for a in range(3) for b in (range(3) if k == "arah" else range(a, 3))}
G["periode"] = pd.cut(Y, [1999, 2010, 2015, 2020, 2026], labels=["2000-2010", "2011-2015", "2016-2020", "2021-2026"]); f = lambda a, b: (G["bendera_" + a] & G["bendera_" + b])
G["KM"], G["KE"], G["EM"] = f("kinetika", "mutu"), f("kinetika", "energi"), f("energi", "mutu"); G["KEM"] = G.KM & G.bendera_energi
O["tumpang_tindih_abstrak_%"] = G.groupby("periode", observed=True)[["KM", "KE", "EM", "KEM"]].mean().mul(100).round(1).assign(n=G.groupby("periode", observed=True).size()).to_dict("index")
json.dump(O, open("hasil/kekokohan.json", "w"), indent=1, default=lambda x: x.item()); print(json.dumps(O, indent=0, default=lambda x: x.item()))
