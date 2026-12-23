import re, pandas as pd
G = pd.read_csv("../02_korpus/korpus_kanonis_610_20261213.csv", low_memory=False).sample(frac=1, random_state=61013).reset_index(drop=True)
G["dok"] = [f"D{i+1:03d}" for i in range(len(G))]; assert len(G) == 610
G[["dok", "id"]].to_csv("kunci_lembar_tema.csv", index=False)
L = pd.DataFrame({"id": G.dok, "judul": G.Title, "abstrak": G.Abstract.map(lambda a: re.sub(r"(?i)\s*(©|copyright).*$", "", a) if isinstance(a, str) else ""), "kata_kunci": G["Author Keywords"].fillna("")})
for c in "label_utama kinetika energi mutu mutu_bioaktif ragu alasan".split(): L[c] = ""
L.to_csv("pengode_label/lembar_tema.csv", index=False)
s = L.sample(200, random_state=200).sort_index(); s.to_csv("pengode_label/lembar_tema_sampel200.csv", index=False)
print(len(L), L.id.is_unique, "tanpa abstrak", (L.abstrak == "").sum(), "tanpa kata kunci", (L.kata_kunci == "").sum(), "| sampel", len(s), "tanpa abstrak", (s.abstrak == "").sum(), list(L.columns))
