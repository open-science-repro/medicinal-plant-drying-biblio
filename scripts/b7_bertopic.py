"""BERTopic pada dua set vektor; topik konsisten = pasangan terbaik timbal balik dengan Jaccard dokumen >= 0,40."""
import sys; sys.path.insert(0, "skrip"); from inti import *; from bertopic import BERTopic; from bertopic.vectorizers import ClassTfidfTransformer; from umap import UMAP; from hdbscan import HDBSCAN; from sklearn.feature_extraction.text import CountVectorizer, ENGLISH_STOP_WORDS
G, _, _ = muat("gabungan"); D = [(t + ". " + re.sub(r"(?i)\s*(©|copyright).*$", "", a if isinstance(a, str) else "")) for t, a in zip(G.Title, G.Abstract)]
SW = list(ENGLISH_STOP_WORDS | set("drying dried dry dryer study results using used effect effects different method methods conditions respectively showed compared values high low higher lowest highest samples time temperature temperatures process model based min ml kg mg analysis increased obtained significant content".split()))
cv = CountVectorizer(stop_words=SW, min_df=3, ngram_range=(1, 2), token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z-]{2,}\b"); X1 = CountVectorizer(stop_words=SW, min_df=3, ngram_range=(1, 2), token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z-]{2,}\b", binary=True).fit(D); Xb = X1.transform(D).tocsc(); voc = X1.vocabulary_
def npmi(ws):
    v = []; n = len(D)
    for i, a in enumerate(ws):
        for b in ws[i+1:]:
            if a in voc and b in voc:
                A, B_ = Xb[:, voc[a]], Xb[:, voc[b]]; pab = A.multiply(B_).sum() / n; pa, pb = A.sum() / n, B_.sum() / n; v.append(-1 if pab == 0 else np.log(pab / (pa * pb)) / -np.log(pab))
    return float(np.mean(v))
def jalankan(V, seed, mcs=12):
    t = BERTopic(umap_model=UMAP(n_neighbors=15, n_components=5, min_dist=0, metric="cosine", random_state=seed), hdbscan_model=HDBSCAN(min_cluster_size=mcs, min_samples=5, prediction_data=True), vectorizer_model=cv, ctfidf_model=ClassTfidfTransformer(reduce_frequent_words=True), calculate_probabilities=False); z, _ = t.fit_transform(D, V); return t, np.array(z)
O = {}; H = {}
for f in ("qwen3_8b", "gemini_2"):
    V = np.load(f"embedding/{f}.npy"); run = [jalankan(V, s) for s in range(42, 52)]; a = np.array([[ARI(p[1], q[1]) for q in run] for p in run]); b = int(a.sum(1).argmax()); t, z = run[b]
    O[f] = dict(seed_medoid=42 + b, topik=len(set(z)) - (-1 in z), pencilan=int((z == -1).sum()), ari_antar_seed_median=round(float(np.median(a[np.triu_indices(10, 1)])), 3), topik_per_seed=[len(set(p[1])) - 1 for p in run], npmi_rata=round(float(np.mean([npmi([w for w, _ in t.get_topic(k)[:10]]) for k in set(z) - {-1}])), 3)); H[f] = (t, z)
(t1, z1), (t2, z2) = H["qwen3_8b"], H["gemini_2"]; k1, k2 = sorted(set(z1) - {-1}), sorted(set(z2) - {-1}); J = np.array([[((z1 == a) & (z2 == b)).sum() / ((z1 == a) | (z2 == b)).sum() for b in k2] for a in k1])
O["ari_antarmodel"] = round(ARI(z1, z2), 3); both = (z1 >= 0) & (z2 >= 0); O["ari_antarmodel_tanpa_pencilan"] = round(ARI(z1[both], z2[both]), 3); rows = []
for i, a in enumerate(k1):
    j = int(J[i].argmax()); ok = J[i, j] >= .4 and J[:, j].argmax() == i; inti = (z1 == a) & (z2 == k2[j]); g = G[inti]
    rows.append(dict(qwen=a, gemini=k2[j], jaccard=round(J[i, j], 2), konsisten=ok, n_qwen=int((z1 == a).sum()), n_inti=int(inti.sum()), kata_qwen=", ".join(w for w, _ in t1.get_topic(a)[:8]), kata_gemini=", ".join(w for w, _ in t2.get_topic(k2[j])[:8]), utama=int((g.asal_korpus == "utama").sum()), hhbk=int(g.hhbk.notna().sum()), tahun_median=float(g.Year.median()) if len(g) else None, porsi_2021_2026=round(float((g.Year >= 2021).mean()), 2) if len(g) else None))
T = pd.DataFrame(rows); T.to_csv("hasil/topik_konsistensi.csv", index=False); O["konsisten"] = int(T.konsisten.sum()); O["dokumen_di_topik_konsisten"] = int(T[T.konsisten].n_inti.sum()); G.assign(qwen=z1, gemini=z2)[["id", "Title", "qwen", "gemini"]].to_csv("hasil/topik_dokumen.csv", index=False)
json.dump(O, open("hasil/bertopic.json", "w"), indent=1); print(json.dumps(O)); print(T.to_string(max_colwidth=110))
