import pandas as pd, json, os
A = pd.read_csv("suplemen_hhbk_rekaman.csv")
os.makedirs("skrining_pengode2", exist_ok=True)
Q = A[A.indeks_scopus != "tidak"]
Q.assign(**{"EID/OAID": Q.EID.fillna(Q.OAID), "Author Keywords": ""})[["no", "EID/OAID", "Title", "Abstract", "Author Keywords"]].to_csv("skrining_pengode2/lembar_suplemen.csv", index=False)
n = lambda s: [f"S{int(x):03d}" for x in s.split()]
# species group: (records, tier, medicinal/aromatic?)
INC = {
 "bambu, rebung": (n("11 40 143 155 156 171 177 178 200 206"), "H1", 0), "bambu, buluh": (n("10 17 26 49 53 55 72 123"), "H1", 0),
 "gabus Quercus suber": (n("137 151 162 182 185"), "H1", 0), "jamur liar (matsutake, Boletus, chanterelle, truffle)": (n("18 22 27 45 46 54 80 83 89 92 111 126"), "H1", 0),
 "Eucalyptus, daun": (n("98 207"), "H1", 1), "Juniperus": (n("7"), "H1", 1), "Pinus/Araucaria, biji": (n("50 295"), "H1", 0), "Quercus, biji": (n("65"), "H1", 0),
 "Terminalia arjuna, kulit batang": (n("166"), "H1", 1), "Aquilaria": (n("233"), "H1", 1), "hasil pungut liar (Fragaria vesca, Vaccinium, Allium roseum, tumbuhan liar Etiopia)": (n("24 103 120 146"), "H1", 0),
 "murbei dan Hippophae sebagai hasil hutan": (n("16"), "H1", 1), "Olea, daun liar dan budi daya": (n("75"), "H1", 1),
 "Hippophae": (n("20 47 51 57 61 64 74 130 153 157 175"), "H1", 1), "Crataegus": (n("3 30 38 62 67 81 108 116 132 140 147 149 150 170"), "H2", 1),
 "Rosa, buah": (n("25 35 37 82 96 168 180 193 201 203 205 288"), "H1", 1), "Laurus nobilis": (n("95 112 138 154 174 190 261"), "H2", 1),
 "Ginkgo": (n("48 85 87 94 109 129"), "H2", 1), "Tilia": (n("76 106"), "H2", 1), "Ceratonia": (n("79 86 99 141"), "H2", 0), "Prunus laurocerasus": (n("107 189"), "H2", 0),
 "Vitellaria": (n("59"), "H2", 0), "Moringa": (n("218 241 248 249"), "H2", 1), "Asparagus racemosus": (n("125 181"), "bukan", 1)}
E2 = n("70 115 145 165 199 297")
E3 = n("5 8 13 15 36 56 63 66 73 60 78 102 105 114 121 128 101 160 167 169 188 68 159 186 172 265 296")
LNG = n("236"); CP = n("238")
dec = {}
for sp, (L, h, m) in INC.items():
    for x in L: assert x not in dec; dec[x] = ("inklusi", "INK", sp, h, m)
for c, L in [("E2", E2), ("E3", E3), ("BHS", LNG), ("PROS", CP)]:
    for x in L: assert x not in dec, x; dec[x] = ("eksklusi", c, "", "", "")
rows = []
for r in A.itertuples():
    if r.indeks_scopus == "tidak": assert dec.get(r.no, ("eksklusi",))[0] != "inklusi", r.no; v = ("eksklusi", "IDX", "", "", "")
    else: v = dec.get(r.no, ("eksklusi", "E1", "", "", ""))
    rows.append((r.no, r.EID, r.OAID, r.DOI, r.Title, r.Year, r.Source, r.asal, r.indeks_scopus, *v, "judul+abstrak" if isinstance(r.Abstract, str) else "judul saja"))
S = pd.DataFrame(rows, columns="no EID OAID DOI Judul Tahun Sumber asal indeks keputusan kode spesies hhbk obat bahan_baca".split())
S.to_csv("keputusan_skrining_suplemen.csv", index=False)
f = json.load(open("alur_suplemen.json")); f["jurnal_tidak_terindeks_dikeluarkan"] = int((S.kode == "IDX").sum()); f["diskrining_judul_abstrak"] = int((S.kode != "IDX").sum())
f["eksklusi"] = S[(S.keputusan == "eksklusi") & (S.kode != "IDX")].kode.value_counts().to_dict(); I = S[S.keputusan == "inklusi"]
f["masuk"] = len(I); f["masuk_per_asal"] = I.asal.value_counts().to_dict(); f["masuk_per_tingkat"] = I.hhbk.value_counts().to_dict(); f["masuk_tanpa_abstrak"] = int((I.bahan_baca == "judul saja").sum())
json.dump(f, open("alur_suplemen.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(f, indent=1, ensure_ascii=False))
print("\nE1 periksa:"); [print(r.no, r.Judul[:105]) for r in S[S.kode == "E1"].itertuples()]
