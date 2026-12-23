"""Analisis eksploratif dokumen campuran menurut rancangan_dokumen_campuran.md. Pakai: <korpus> <label.csv> <keluaran> [ulangan]"""
import sys
exec(open("skrip/b2_model_nol.py").read().split("ac = lambda")[0])
ya = lambda c: (LB[c].astype(str) == "ya").to_numpy(); u = LB.label_utama.to_numpy()
E, Q, K, X = (u == v for v in ("energi-sistem", "mutu", "kinetika", "campuran")); XEQ = X & ya("energi") & ya("mutu")
PAS = {"X_EQ-E": (XEQ, E), "X_EQ-Q": (XEQ, Q), "X-E": (X, E), "X-Q": (X, Q)}; ANT = {"X_EQ": XEQ, "X": X, "K": K}
def st(W, jalur=True):
    r = [hit(W, a, b) for a, b in PAS.values()]
    if jalur: e, q = W @ E.astype(np.float32), W @ Q.astype(np.float32); r += [float(((e > 0) & (q > 0) & m_).sum()) for m_ in ANT.values()] + [float((e * q)[m_].sum()) for m_ in ANT.values()]
    return r
def lapor(ob, nul, nama, W0, Wm):
    A = np.array(nul); p = np.array([min(1, 2 * min((1 + (A[:, i] <= o).sum()), (1 + (A[:, i] >= o).sum())) / (1 + len(A))) for i, o in enumerate(ob)]); ph = np.r_[holm(p[:4]), holm(p[4:])] if len(ob) > 4 else holm(p); g = np.random.default_rng(99); bt = np.full((2000, 4), np.nan)
    for b in range(2000):
        w = np.bincount(g.integers(0, n, n), minlength=n).astype(np.float32)
        for i, (x, y) in enumerate(PAS.values()): e = hit(Wm, x, y, w); bt[b, i] = hit(W0, x, y, w) / e if e > 0 else np.nan
    return {k: dict(teramati=ob[i], harapan=round(float(A[:, i].mean()), 2), OE=round(float(ob[i] / A[:, i].mean()), 3), nol95=[round(float(v / A[:, i].mean()), 3) for v in np.percentile(A[:, i], [2.5, 97.5])], p=round(float(p[i]), 4), p_holm=round(float(ph[i]), 4), bootstrap95=[round(float(v), 3) for v in np.nanpercentile(bt[:, i], [2.5, 97.5])] if i < 4 else None) for i, k in enumerate(nama)}
O = dict(korpus=korpus, n={k: int(v.sum()) for k, v in dict(E=E, Q=Q, K=K, X=X, X_EQ=XEQ).items()}, ulangan=NR)
dd = d.copy(); ada = set(zip(s.tolist(), dd.tolist())); nul = []; Wm = np.zeros((n, n)); W0 = adj(s, d)
def tukar(t):
    for i, j in rng.integers(0, m, (t, 2)).tolist():
        a, b, c, e = int(s[i]), int(dd[i]), int(s[j]), int(dd[j])
        if b == e or a == e or c == b or Y[e] > Y[a] or Y[b] > Y[c] or (a, e) in ada or (c, b) in ada: continue
        ada.difference_update([(a, b), (c, e)]); ada.update([(a, e), (c, b)]); dd[i], dd[j] = e, b
tukar(40 * m)
for _ in range(NR): tukar(5 * m); W = adj(s, dd); Wm += W; nul.append(st(W))
O["sitasi"] = lapor(st(W0), nul, list(PAS) + ["dok_penghubung_" + k for k in ANT] + ["jalur_" + k for k in ANT], W0, (Wm / NR).astype(np.float32))
hp = [set(B.indices[B.indptr[i]:B.indptr[i + 1]].tolist()) for i in range(n)]; W0 = sama(hp)
def curve(t):
    for i, j in rng.integers(0, n, (t, 2)):
        if i == j: continue
        a, b = hp[i], hp[j]; sh = a & b; v = list((a | b) - sh); k = len(a) - len(sh)
        if 0 < k < len(v): rng.shuffle(v); hp[i] = sh | set(v[:k]); hp[j] = sh | set(v[k:])
curve(20 * n); nul = []; Wm = np.zeros((n, n))
for _ in range(NR): curve(5 * n); W = sama(hp); Wm += W; nul.append(st(W, False))
O["rujukan_bersama"] = lapor(st(W0, False), nul, list(PAS), W0, (Wm / NR).astype(np.float32))
json.dump(O, open(nama, "w"), indent=1); print(json.dumps(O, indent=0)[:200])
