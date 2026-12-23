"""Main path (SPC) pada DAG sitasi langsung; tepi berlawanan tahun dibuang, siklus setahun dibuang."""
import sys; sys.path.insert(0, "skrip"); from inti import *
korpus = sys.argv[1]; G, R, C = muat(korpus); G = G.set_index("id"); n0 = len(C); C = C[C.td <= C.ts]; E = list(zip(C.disitasi, C.sitator))
g = ig.Graph.TupleList(E, directed=True); fas = g.feedback_arc_set(); g.delete_edges(fas); assert g.is_dag(); O = dict(korpus=korpus, tepi_awal=n0, tepi_tahun_terbalik=n0 - len(C), tepi_siklus_dibuang=len(fas))
def spc(g):
    o = g.topological_sorting(); f = [0] * g.vcount(); b = [0] * g.vcount()
    for v in o: p = g.predecessors(v); f[v] = sum(f[u] for u in p) if p else 1
    for v in reversed(o): q = g.successors(v); b[v] = sum(b[u] for u in q) if q else 1
    return [f[e.source] * b[e.target] for e in g.es]
def jalur(g, k=10):
    w = spc(g); g.es["spc"] = w; top = sorted(range(len(w)), key=lambda i: -w[i])[:k]; S = set()
    for e in top:
        v = g.es[e].target; S.add(e)
        while g.outdegree(v): x = max(g.incident(v, "out"), key=lambda i: w[i]); S.add(x); v = g.es[x].target
        v = g.es[e].source
        while g.indegree(v): x = max(g.incident(v, "in"), key=lambda i: w[i]); S.add(x); v = g.es[x].source
    return S, w
def nodes(g, S): return {g.vs[v]["name"] for e in S for v in g.es[e].tuple}
S1, w = jalur(g, 1); S10, _ = jalur(g, 10); T = sum(w); n1, n10 = nodes(g, S1), nodes(g, S10); rng = np.random.default_rng(5); hit = {x: 0 for x in n10}; h1 = {x: 0 for x in n1}; J = []
for _ in range(300):
    h = g.copy(); h.delete_edges(rng.choice(g.ecount(), int(.1 * g.ecount()), replace=False).tolist()); q = nodes(h, jalur(h, 10)[0]); q1 = nodes(h, jalur(h, 1)[0]); J.append(len(q & n10) / len(q | n10))
    for x in hit: hit[x] += x in q
    for x in h1: h1[x] += x in q1
O.update(simpul=g.vcount(), komponen_terbesar=g.connected_components("weak").giant().vcount(), jalur_tunggal=len(n1), key_route10=len(n10), jaccard_hapus10persen=round(float(np.median(J)), 3))
D = G.loc[sorted(n10, key=lambda x: (G.Year[x], x)), ["Year", "Title", "DOI", "tema", "label"]].assign(tunggal=lambda t: t.index.isin(n1), stabil_kr=lambda t: [round(hit[x] / 300, 2) for x in t.index], stabil_tunggal=lambda t: [round(h1[x] / 300, 2) if x in h1 else "" for x in t.index])
D.to_csv(f"hasil/mainpath_{korpus}.csv"); pd.DataFrame([(g.vs[g.es[e].source]["name"], g.vs[g.es[e].target]["name"], w[e] / T) for e in S10], columns=["dari", "ke", "spc"]).to_csv(f"hasil/mainpath_tepi_{korpus}.csv", index=False)
O["tema_jalur"] = D.tema.value_counts().to_dict(); json.dump(O, open(f"hasil/mainpath_{korpus}.json", "w"), indent=1); print(O); print(D.drop(columns="DOI").to_string(max_colwidth=85))
