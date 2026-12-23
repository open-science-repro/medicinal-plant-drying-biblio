"""Kepekaan: rujukan bersama dihitung dari referenced_works OpenAlex (sudah tingkat karya), karena kunci string Scopus terpecah antaredisi/ejaan. Rancangan null sama dengan b2 (curveball, 2.000 ulangan, bootstrap dokumen)."""
import sys; sys.path.insert(0, "skrip"); from inti import *
G, R, C = muat("utama"); P = pd.read_csv("../02_korpus/openalex_pelengkap.csv").set_index("idx").oa_referenced_works
ro = pd.DataFrame([(i, w) for i in G.id for w in str(P.get(int(i[1:]))).split("|") if w.startswith("http")], columns=["id", "ref"]).drop_duplicates(); pakai = G.id.isin(ro.id).to_numpy(); G = G[pakai].reset_index(drop=True)
LB = pd.read_csv("label_final/final.csv").set_index("id").loc[G.id]; L = LB.label_utama.map({"kinetika": 0, "energi-sistem": 1, "mutu": 2}).fillna(3).astype(int).to_numpy(); B, _ = matriks(G, ro); n, nr = B.shape; rng = np.random.default_rng(7); NR = 2000
Z = [(L == k).astype(np.float32) for k in range(3)]; PR = {"energi-mutu": (1, 2), "kinetika-energi": (0, 1), "kinetika-mutu": (0, 2)}; hp = [set(B.indices[B.indptr[i]:B.indptr[i+1]].tolist()) for i in range(n)]
def sama(hp): M = sp.csr_matrix((np.ones(sum(map(len, hp)), dtype=np.float32), (np.repeat(np.arange(n), [len(h) for h in hp]), np.fromiter((x for h in hp for x in h), int))), (n, nr)); W = (M @ M.T).toarray(); np.fill_diagonal(W, 0); return W
def curve(t):
    for i, j in rng.integers(0, n, (t, 2)):
        if i == j: continue
        a, b = hp[i], hp[j]; sh = a & b; u = list((a | b) - sh); k = len(a) - len(sh)
        if 0 < k < len(u): rng.shuffle(u); hp[i] = sh | set(u[:k]); hp[j] = sh | set(u[k:])
W0 = sama(hp); h = lambda W, w=1: np.array([float((Z[a]*w) @ W @ (Z[b]*w)) for a, b in PR.values()]); ob = h(W0); curve(20*n); A = []; Wm = np.zeros((n, n))
for _ in range(NR): curve(5*n); W = sama(hp); Wm += W; A.append(h(W))
A = np.array(A); Wm = (Wm/NR).astype(np.float32); p = np.array([min(1, 2*min((1+(A[:, i] <= ob[i]).sum()), (1+(A[:, i] >= ob[i]).sum()))/(1+NR)) for i in range(3)]); o = np.argsort(p); ph = np.empty(3); r = 0
for i, j in enumerate(o): r = max(r, min(1, (3-i)*p[j])); ph[j] = r
g2 = np.random.default_rng(99); bt = []
for _ in range(2000): w = np.bincount(g2.integers(0, n, n), minlength=n).astype(np.float32); bt.append(h(W0, w)/h(Wm, w))
bt = np.array(bt); O = dict(n=n, rujukan=nr, hasil={k: dict(teramati=float(ob[i]), harapan=round(float(A[:, i].mean()), 1), OE=round(float(ob[i]/A[:, i].mean()), 3), p_holm=round(float(ph[i]), 4), bootstrap95=[round(float(q), 3) for q in np.percentile(bt[:, i], [2.5, 97.5])]) for i, k in enumerate(PR)})
json.dump(O, open("hasil/rujukan_openalex_492.json", "w"), indent=1); print(O)
