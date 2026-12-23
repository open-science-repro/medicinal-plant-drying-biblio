import sys; sys.path.insert(0, "skrip"); from spesies import *; import pandas as pd; from collections import Counter
G = pd.read_csv("../02_korpus/korpus_kanonis_610_20261213.csv", low_memory=False); D = [deteksi(t, a) for t, a in zip(G.Title, G.Abstract)]
G["spesies_cocok"] = ["; ".join(sorted(h)) for h, _ in D]; G["sumber_spesies"] = [s for _, s in D]
G[["id", "Title", "spesies_cocok", "sumber_spesies"]].to_csv("hasil/spesies_per_rekaman.csv", index=False)
print(G.sumber_spesies.value_counts().to_dict(), "nama baku terpakai", len({x for h, _ in D for x in h}))
print("judul memuat kata mint:", G.Title.str.contains(r"(?i)\bmints?\b").sum(), "terdeteksi mint:", G[G.Title.str.contains(r"(?i)\bmints?\b")].spesies_cocok.str.contains("mint").sum())
print(Counter(x for h, _ in D for x in h).most_common(90))
print("\n30 ACAK"); [print(r.id, "|", r.Title[:130], "=>", r.spesies_cocok, f"[{r.sumber_spesies}]") for r in G.sample(30, random_state=20261213).itertuples()]
print("\nJUDUL TANPA SPESIES"); [print(r.id, "|", r.Title[:140], "=>", r.spesies_cocok[:140]) for r in G[G.sumber_spesies != "judul"].itertuples()]

print("\nBINOMIAL DI JUDUL YANG TIDAK TERTANGKAP")
import re
for r in G.itertuples():
    for b in re.findall(r"\(([A-Z][a-z]+ [a-z]{4,})", r.Title):
        if not cari(b): print(r.id, b, "=>", r.spesies_cocok)
