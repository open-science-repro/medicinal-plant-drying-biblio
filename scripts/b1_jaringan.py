import sys; sys.path.insert(0, "skrip"); from inti import *
korpus = sys.argv[1]; G, R, C = muat(korpus); O = {"korpus": korpus, "n": len(G)}; rng = np.random.default_rng(20261213)
O["bendera"] = {x: int(G["bendera_" + x].sum()) for x in ("kinetika", "energi", "mutu")}; O["tema"] = G.tema.value_counts().to_dict(); O["tema_judul"] = G.tema_judul.value_counts().to_dict()
B, refs = matriks(G, R); g = raksasa(kopling(B)); idx = np.array(g.vs["i"]); O["kopling"] = dict(rujukan_dipakai=B.shape[1], simpul=g.vcount(), tepi=g.ecount(), di_luar_komponen=len(G) - g.vcount())
m, st = leiden(g); O["leiden"] = st; O["resolusi"] = {}
for r in (.5, .75, 1.25, 1.5):
    mm, s = leiden(g, r, 20); s["ari_vs_res1"] = round(ARI(m, mm), 3); O["resolusi"][r] = s
a, jac = [], {k: [] for k in set(m)}
for b in range(200):
    s = np.sort(rng.choice(g.vcount(), int(.8 * g.vcount()), replace=False)); h = g.induced_subgraph(s.tolist())
    p = np.array(la.find_partition(h, la.RBConfigurationVertexPartition, weights="w", seed=b, n_iterations=-1).membership); a.append(ARI(m[s], p))
    for k in jac:
        A = set(np.where(m[s] == k)[0]); jac[k].append(max(len(A & set(np.where(p == q)[0])) / len(A | set(np.where(p == q)[0])) for q in set(p)) if A else 0)
O["bootstrap80_ari"] = dict(median=round(float(np.median(a)), 3), p5=round(float(np.percentile(a, 5)), 3), p95=round(float(np.percentile(a, 95)), 3), ulangan=200)
G["klaster"] = -1; G.loc[idx, "klaster"] = m; T = G.loc[idx]
O["nmi_klaster_tema"] = round(NMI(T.klaster, T.tema), 3); pm = [NMI(T.klaster, rng.permutation(T.tema)) for _ in range(1000)]; O["nmi_permutasi_p95"] = round(float(np.percentile(pm, 95)), 3)
deg = dict(zip(idx, g.strength(weights="w"))); rows = []
for k, t in T.groupby("klaster"):
    q = dict(klaster=int(k), n=len(t), jaccard_bootstrap=round(float(np.mean(jac[k])), 2), tahun_median=int(t.Year.median()))
    for x in ("kinetika", "energi", "mutu"): q["judul_%" + x] = round(100 * t["judul_" + x].mean()); q["tema_%" + x] = round(100 * (t.tema == x).mean())
    q["hhbk"] = int(t.hhbk.notna().sum()); q["hhbk_ketat"] = int(t.hhbk_ketat.sum())
    w = pd.Series(" ".join(t.Title.str.lower()).split()).str.strip(".,:;()"); w = w[~w.isin("of the and in on a for drying by with using from to an dried effect effects leaves l at its under as different during".split())].value_counts().head(9); q["kata"] = ", ".join(w.index)
    q["pusat"] = " || ".join(t.loc[sorted(t.index, key=lambda i: -deg[i])[:4], "id"] + " " + t.loc[sorted(t.index, key=lambda i: -deg[i])[:4], "Title"].str[:70]); rows.append(q)
K_ = pd.DataFrame(rows); K_.to_csv(f"hasil/klaster_{korpus}.csv", index=False); G[["id", "Title", "Year", "klaster", "tema", "tema_judul", "label", "hhbk", "objek_bahan"]].to_csv(f"hasil/keanggotaan_{korpus}.csv", index=False)
json.dump(O, open(f"hasil/jaringan_{korpus}.json", "w"), indent=1, default=str); print(json.dumps(O, indent=0, default=str)); print(K_.drop(columns="pusat").to_string())
