import re, json, numpy as np, pandas as pd, scipy.sparse as sp, igraph as ig, leidenalg as la
from sklearn.metrics import adjusted_rand_score as ARI, normalized_mutual_info_score as NMI
K = r"kinetic|thin[- ]layer|diffusivit|activation energy|mathematical model|modell?ing|drying model|midilli|page model|drying (?:characteristic|behavio|curve)|moisture ratio"
E = r"energ|exerg|solar|heat pump|collector|thermal (?:performance|efficiency|storage)|phase change|drying efficiency|dryer (?:performance|design)|photovoltaic|payback|econom"
Q = r"phenol|flavonoid|antioxida|essential oil|volatile|curcumin|gingerol|shogaol|ginsenoside|saponin|steviol|stevioside|bioactiv|phytochem|vitamin|ascorbic|carotenoid|chlorophyll|anthocyanin|terpen|aroma"
def muat(korpus):
    G = pd.read_csv("../02_korpus/korpus_kanonis_610_20261213.csv", low_memory=False)
    if korpus == "utama": G = G[G.asal_korpus == "utama"]
    G = G.reset_index(drop=True); R = pd.read_csv("../02_korpus/rujukan_gabungan.csv"); R = R[R.id.isin(G.id)]
    C = pd.read_csv("../02_korpus/sitasi_internal_gabungan.csv"); C = C[C.sitator.isin(G.id) & C.disitasi.isin(G.id)]
    sc = {}
    for n, p in (("kinetika", K), ("energi", E), ("mutu", Q)):
        t = G.Title.str.lower().map(lambda s: len(set(re.findall(p, s)))); a = G.Abstract.fillna("").str.lower().map(lambda s: len(set(re.findall(p, s))))
        G["judul_" + n] = t > 0; G["bendera_" + n] = (t > 0) | (a > 0); sc[n] = 3 * t + a
    S = pd.DataFrame(sc); m = S.max(axis=1); one = S.eq(m, axis=0).sum(axis=1) == 1
    G["tema"] = np.where((m > 0) & one, S.idxmax(axis=1), "campuran")
    jt = G[["judul_kinetika", "judul_energi", "judul_mutu"]].to_numpy()
    G["tema_judul"] = [["kinetika", "energi", "mutu"][int(np.argmax(x))] if x.sum() == 1 else "campuran" for x in jt]
    return G, R, C
def matriks(G, R, minimal=2):
    n = R.groupby("ref").id.nunique(); R = R[R.ref.isin(n[n >= minimal].index)]
    ii = {x: i for i, x in enumerate(G.id)}; rf = {x: i for i, x in enumerate(sorted(R.ref.unique()))}
    return sp.csr_matrix((np.ones(len(R)), (R.id.map(ii), R.ref.map(rf))), (len(G), len(rf))), list(rf)
def kopling(B, min_bersama=2):
    W = (B @ B.T).tocoo(); d = np.asarray(B.sum(1)).ravel(); k = (W.row < W.col) & (W.data >= min_bersama)
    r, c, w = W.row[k], W.col[k], W.data[k]; g = ig.Graph(n=B.shape[0], edges=list(zip(r.tolist(), c.tolist()))); g.es["w"] = (w / np.sqrt(d[r] * d[c])).tolist(); g.vs["i"] = list(range(B.shape[0])); return g
def raksasa(g): return g.connected_components().giant()
def leiden(g, res=1.0, seeds=100):
    P = [la.find_partition(g, la.RBConfigurationVertexPartition, weights="w", resolution_parameter=res, seed=s, n_iterations=-1) for s in range(seeds)]
    b = max(P, key=lambda p: p.quality()); a = [ARI(b.membership, p.membership) for p in P]
    return np.array(b.membership), dict(modularitas=round(g.modularity(b.membership, weights="w"), 4), k=len(set(b.membership)), ari_antar_seed_median=round(float(np.median(a)), 3), ari_antar_seed_min=round(float(min(a)), 3))
