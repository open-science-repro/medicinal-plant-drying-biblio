"""Uji antartema menurut rancangan_model_nol.md.
Pakai: b2_model_nol.py <utama|gabungan|gabungan_tanpa_bahan> <label.csv: id,label_utama,kinetika,energi,mutu[,mutu_bioaktif,ragu]> <nama_keluaran> [ulangan]"""
import sys; sys.path.insert(0, "skrip"); from inti import *; from spesies import deteksi
korpus, flab, nama = sys.argv[1:4]; NR = int(sys.argv[4]) if len(sys.argv) > 4 else 2000; rng = np.random.default_rng(7)
G, R, C = muat("utama" if korpus == "utama" else "gabungan")
if korpus == "gabungan_tanpa_bahan": G = G[~G.objek_bahan].reset_index(drop=True); R = R[R.id.isin(G.id)]; C = C[C.sitator.isin(G.id) & C.disitasi.isin(G.id)]
LB = pd.read_csv(flab).set_index("id"); assert G.id.isin(LB.index).all(), "ada dokumen tanpa label"; LB = LB.loc[G.id]; n = len(G); N = ["kinetika", "energi", "mutu"]; PS = [(a, b) for a in range(3) for b in range(a, 3)]; FOK = [(1, 2), (0, 1), (0, 2)]
L = LB.label_utama.map({"kinetika": 0, "energi-sistem": 1, "mutu": 2}).fillna(3).astype(int).to_numpy(); Y = G.Year.astype(int).to_numpy(); ix = {x: i for i, x in enumerate(G.id)}
SP = [deteksi(t, a)[0] for t, a in zip(G.Title, G.Abstract)]; KS = np.array([[2 if not (a and b) else 0 if a & b else 1 for b in SP] for a in SP])  # 0 sespesies, 1 beda, 2 tidak diketahui
C = C[C.td <= C.ts]; s = C.sitator.map(ix).to_numpy(); d = C.disitasi.map(ix).to_numpy(); m = len(s)
B, _ = matriks(G, R); nr = B.shape[1]
def adj(a, b): M = np.zeros((n, n), dtype=np.float32); np.add.at(M, (a, b), 1); return M + M.T
def sama(hp): M = sp.csr_matrix((np.ones(sum(map(len, hp)), dtype=np.float32), (np.repeat(np.arange(n), [len(h) for h in hp]), np.fromiter((x for h in hp for x in h), int))), (n, nr)); W = (M @ M.T).toarray(); np.fill_diagonal(W, 0); return W
Zu = [L == k for k in range(3)]; SET = {"label_utama": {(a, b): (Zu[a], Zu[b]) for a, b in PS}}
for v, kol in (("kolom_ya_tidak", N), ("kolom_mutu_bioaktif", ["kinetika", "energi", "mutu_bioaktif"])):
    if all(c in LB for c in kol):
        F = [(LB[c].astype(str).str.lower() == "ya").to_numpy() for c in kol]; SET[v] = {(a, b): (F[a] & ~F[b], F[b] & ~F[a]) for a, b in FOK}
if "ragu" in LB: yk = (LB.ragu.astype(str).str.lower() != "ya").to_numpy(); SET["tanpa_ragu"] = {(a, b): (Zu[a] & yk, Zu[b] & yk) for a, b in PS}
def hit(W, x, y, w=None):
    X = x.astype(np.float32) * (1 if w is None else w); Z = y.astype(np.float32) * (1 if w is None else w); v = float(X @ W @ Z); return v / 2 if (x is y or (x == y).all()) else v
def semua(W): return {k: [hit(W, x, y) for x, y in S.values()] for k, S in SET.items()}
def holm(p):
    o = np.argsort(p); q = np.empty(len(p)); r = 0.0
    for i, j in enumerate(o): r = max(r, min(1, (len(p) - i) * p[j])); q[j] = r
    return q
def ringkas(ob, nul, Wob=None, Wn=None):
    out = {}
    for k, S in SET.items():
        A = np.array([x[k] for x in nul]); o = np.array(ob[k]); mu = A.mean(0); p = np.array([min(1, 2 * min((1 + (A[:, i] <= o[i]).sum()), (1 + (A[:, i] >= o[i]).sum())) / (1 + len(A))) for i in range(len(o))]); key = list(S); fi = [key.index(f) for f in FOK]; ph = dict(zip(FOK, holm(p[fi]))); bt = None
        if Wob is not None:
            bt = np.full((2000, len(key)), np.nan); g2 = np.random.default_rng(99)
            for b in range(2000):
                w = np.bincount(g2.integers(0, n, n), minlength=n).astype(np.float32)
                for i, (x, y) in enumerate(S.values()):
                    e = hit(Wn, x, y, w); bt[b, i] = hit(Wob, x, y, w) / e if e > 0 else np.nan
        out[k] = {f"{N[a]}-{N[b]}": dict(teramati=o[i], harapan=round(float(mu[i]), 1), OE=round(float(o[i] / mu[i]), 3) if mu[i] else None, nol95=[round(float(q / mu[i]), 3) for q in np.percentile(A[:, i], [2.5, 97.5])] if mu[i] else None, p=round(float(p[i]), 4), p_holm=round(float(ph[(a, b)]), 4) if (a, b) in ph else None, bootstrap95=[round(float(q), 3) for q in np.nanpercentile(bt[:, i], [2.5, 97.5])] if bt is not None else None) for i, (a, b) in enumerate(key)}
    return out
def putaran(jaga, kls=None):
    dd = d.copy(); ada = set(zip(s.tolist(), dd.tolist())); nul, Wm, ku = [], np.zeros((n, n), np.float64), []
    def tukar(t):
        for i, j in rng.integers(0, m, (t, 2)).tolist():
            a, b, c, e = int(s[i]), int(dd[i]), int(s[j]), int(dd[j])
            if b == e or a == e or c == b or Y[e] > Y[a] or Y[b] > Y[c] or (a, e) in ada or (c, b) in ada: continue
            if jaga and sorted((KS[a, b], KS[c, e])) != sorted((KS[a, e], KS[c, b])): continue
            ada.difference_update([(a, b), (c, e)]); ada.update([(a, e), (c, b)]); dd[i], dd[j] = e, b
    tukar((60 if jaga else 40) * m)
    for _ in range(NR):
        tukar(5 * m)
        if jaga: k = KS[s, dd]; nul.append([semua(adj(s[k == c], dd[k == c])) for c in range(2)])
        else: W = adj(s, dd); Wm += W; nul.append(semua(W)); ku.append(1 - len(set(zip(s.tolist(), dd.tolist())) & set(zip(s.tolist(), d.tolist()))) / m)
    return nul, (Wm / NR).astype(np.float32), ku
ac = lambda nul, i: round(float(np.corrcoef([x["label_utama"][i] for x in nul][:-1], [x["label_utama"][i] for x in nul][1:])[0, 1]), 3); iem = PS.index((1, 2))
O = dict(korpus=korpus, berkas_label=flab, n=n, n_label=LB.label_utama.value_counts().to_dict(), tepi=m, ulangan=NR)
W0 = adj(s, d); nul, Wm, ku = putaran(False); O["sitasi_langsung"] = ringkas(semua(W0), nul, W0, Wm); O["diagnostik_sitasi"] = dict(tepi_berubah_rata=round(float(np.mean(ku)), 3), autokorelasi=ac(nul, iem))
hp = [set(B.indices[B.indptr[i]:B.indptr[i + 1]].tolist()) for i in range(n)]; W0 = sama(hp); ob = semua(W0)
def curve(t):
    for i, j in rng.integers(0, n, (t, 2)):
        if i == j: continue
        a, b = hp[i], hp[j]; sh = a & b; u = list((a | b) - sh); k = len(a) - len(sh)
        if 0 < k < len(u): rng.shuffle(u); hp[i] = sh | set(u[:k]); hp[j] = sh | set(u[k:])
curve(20 * n); nul = []; Wm = np.zeros((n, n))
for _ in range(NR): curve(5 * n); W = sama(hp); Wm += W; nul.append(semua(W))
O["rujukan_bersama"] = ringkas(ob, nul, W0, (Wm / NR).astype(np.float32)); O["diagnostik_rujukan"] = dict(autokorelasi=ac(nul, iem))
kb = KS[s, d]; nul, _, _ = putaran(True); O["bersyarat_spesies"] = dict(tepi=dict(zip(("sespesies", "beda_spesies", "tidak_diketahui"), np.bincount(kb, minlength=3).tolist())), **{nm: ringkas(semua(adj(s[kb == c], d[kb == c])), [x[c] for x in nul]) for c, nm in ((0, "sespesies"), (1, "beda_spesies"))})
json.dump(O, open(nama, "w"), indent=1, default=lambda x: x.item())
f = lambda v: f"{v['teramati']:.0f}/{v['harapan']} OE={v['OE']} nol={v['nol95']} pH={v['p_holm']} boot={v['bootstrap95']}"
print(korpus, n, O["n_label"], m, O["diagnostik_sitasi"], O["diagnostik_rujukan"], O["bersyarat_spesies"]["tepi"])
for u in ("sitasi_langsung", "rujukan_bersama"):
    for k in O[u]: [print(u, k, q, f(v)) for q, v in O[u][k].items()]
for u in ("sespesies", "beda_spesies"): [print(u, q, f(v)) for q, v in O["bersyarat_spesies"][u]["label_utama"].items()]
