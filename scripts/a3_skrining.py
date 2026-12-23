import re, json, pandas as pd
d = pd.read_csv("scopus_ezra_20261211.csv")
oa = pd.read_csv("openalex_pelengkap.csv").set_index("idx")
kk = pd.read_csv("kunci_rekaman_korpus.csv", index_col=0)
E1 = {24:"moringa seed food bar with dried tomato", 40:"apple slices coated with basil seed gum", 46:"apple with mint-extract osmotic solution",
      78:"chokeberry/mint osmotic solution on fruit matrix", 86:"apple rings coated with basil seed gum", 117:"breadfruit pulp tea, no medicinal framing",
      125:"peach slices coated with basil seed gum", 160:"sardine fillets marinated with thyme and rosemary", 185:"broccoli rhizome (vegetable)",
      257:"red water lily, food crop; sorption only", 295:"basil-flavoured chicken powder", 316:"tomato skin; moringa oil as solvent",
      340:"green apple peel tea", 353:"moringa seeds as water-treatment coagulant", 363:"pineapple juice with mint, foam-mat",
      391:"red water lily rhizome as food", 393:"lotus rhizome powder as food", 402:"lotus rhizome (vegetable)",
      457:"dehydrated rosemary as cheese additive", 469:"parboiled rice fortified with turmeric", 485:"moringa leaf powder in dry pork sausage"}
E3 = {27:"stability of dried extracts", 33:"foam-mat moringa-sesame milk powder", 67:"spray-dried turmeric extract toxicity",
      148:"basil seed mucilage (hydrocolloid)", 232:"review of spray drying of extracts", 256:"spray-dried lemongrass oil microcapsules",
      273:"basil seed mucilage (hydrocolloid)", 312:"freeze-dried solid dispersion of isolated compound", 348:"formulation of dried crude extracts",
      417:"spray-dried curcumin-piperine solid dispersion", 441:"spray-dried moringa leaf juice"}
E2 = {7:"extraction from dried rhizome", 105:"market survey of dried ginger", 149:"cutting energy of dried plants", 165:"oleoresin extraction kinetics",
      181:"steviol glycoside extraction", 186:"storage of dried leaves", 294:"hydrodistillation of dried mint", 303:"microwave decontamination of dry powder",
      341:"pulverizer for dried leaves", 462:"pharmacognostic specification of dried rhizome", 492:"bioassay fractionation of dried extract",
      524:"LC assay of dried herb and extract"}
ABS_READ = set([33,78,186,257,294,303,353,358,378,386,391,393,402,441,485,222,270,7,27,67,103,105,117,148,149,165,181,185,232,256,312,341,348,
                417,457,462,469,492,524,24,40,46,86,125,160,273,295,316,340,363,76,489,85,26,25,84,355,300,87,132,146,304,335,414,511,126,461,200,43,102,169,261,283,299,427,499,523])
BORDER_IN = {358:"moringa seed for oil: plant part, drying studied", 222:"moringa seed germination + drying", 270:"ginger pomace",
             87:"mint residue", 84:"decontamination by the drying process itself", 355:"microbial quality after drying",
             103:"ginger slices, vacuum conductive drying", 386:"crude-drug processing incl. drying conditions", 378:"ginger slices air drying",
             76:"artichoke framed as medicinal", 489:"Xymalos framed as therapeutic", 85:"Akebia flower medicinal and culinary",
             26:"Passiflora foetida medicinal", 335:"solar dryer adoption for herbal crops", 304:"osmotic dehydration of ginger",
             461:"primary study; small bibliometric section", 102:"oven vs solar drying of five herbs"}
assert not (set(E1)&set(E2)) and not (set(E1)&set(E3)) and not (set(E2)&set(E3))
rows = []
for i, r in d.iterrows():
    if i in E1: k, c = "eksklusi", "E1"; note = E1[i]
    elif i in E3: k, c = "eksklusi", "E3"; note = E3[i]
    elif i in E2: k, c = "eksklusi", "E2"; note = E2[i]
    else: k, c = "inklusi", "INK"; note = BORDER_IN.get(i, "")
    rows.append({"idx": i, "EID": r.EID, "DOI": r.DOI, "Tahun": r.Year, "Judul": r.Title, "Sumber": r["Source title"],
                 "keputusan": k, "kode": c, "dasar": "judul+abstrak" if i in ABS_READ else "judul+pindai_istilah_abstrak", "catatan": note})
S = pd.DataFrame(rows)
S.to_csv("keputusan_skrining.csv", index=False)
S[S.keputusan == "eksklusi"].to_csv("log_eksklusi.csv", index=False)
inc = S[S.keputusan == "inklusi"].idx
F = d.loc[inc].copy()
F.insert(0, "idx", inc.values)
F["kunci_rekaman"] = kk.loc[inc, "kunci"].values
for c in ["oa_id", "oa_route", "oa_ref_n", "oa_oa_status", "oa_is_retracted"]:
    F[c] = oa.loc[inc, c].values
F.to_csv("korpus_final_ezra_20261211.csv", index=False)
# object coverage
txt = (F.Title.fillna("") + " " + F.Abstract.fillna("") + " " + F["Author Keywords"].fillna("") + " " + F["Index Keywords"].fillna("")).str.lower()
OBJ = {"kinetika": r"drying kinetic|thin.layer|diffusivit|activation energy|drying model|mathematical model|\bpage\b|midilli|fick",
       "energi": r"energy consumption|specific energy|exergy|energy efficien|kwh|smer|\benergy\b",
       "sistem_pengering": r"solar dr|heat pump|hybrid|phase change|\bpcm\b|thermal (energy )?storage|collector|control|\biot\b|design|cfd",
       "mutu_bioaktif": r"phenolic|flavonoid|antioxidant|essential oil|volatile|curcumin|gingerol|shogaol|ginsenoside|steviol|bioactive|phytochemical|marker compound|pharmacop",
       "hhbk_ketat": r"non.timber|ntfp|forest product|wild.collect|agarwood|gaharu",
       "hhbk_luas": r"non.timber|ntfp|forest product|wild.collect|agarwood|gaharu|neem|azadirachta|moringa|cinnamon|cinnamomum|eucalyptus|laurus|bay lea|annona|xymalos|paris polyphylla|tinospora"}
cov = {k: int(txt.str.contains(v, regex=True).sum()) for k, v in OBJ.items()}
# share of records with both moisture-kinetics and bioactive quality terms (descriptive only)
kin = txt.str.contains(OBJ["kinetika"]); mut = txt.str.contains(OBJ["mutu_bioaktif"]); en = txt.str.contains(OBJ["energi"])
cov["kinetika_dan_mutu"] = int((kin & mut).sum()); cov["mutu_tanpa_kinetika"] = int((mut & ~kin).sum()); cov["kinetika_energi_mutu"] = int((kin & mut & en).sum())
E = pd.read_csv("sitasi_internal_mentah.csv").drop_duplicates(["sitator_idx", "disitasi_idx"])
Ef = E[E.sitator_idx.isin(set(inc)) & E.disitasi_idx.isin(set(inc))]
flow = {"tanggal_pencarian": "2026-12-11", "basis_data": "Scopus (antarmuka Advanced Search), pelengkap OpenAlex",
        "rekaman_teridentifikasi_scopus": len(d), "duplikat_dihapus": 0, "ditarik_retracted": int((oa.oa_is_retracted == True).sum()),
        "rekaman_diskrining_judul_abstrak": len(d), "dikeluarkan_total": int((S.keputusan == "eksklusi").sum()),
        "dikeluarkan_per_alasan": {c: int((S.kode == c).sum()) for c in ["E1", "E3", "E2"]},
        "korpus_final": int(len(F)), "artikel": int((F["Document Type"] == "Article").sum()), "review": int((F["Document Type"] == "Review").sum()),
        "tercocok_openalex": {"doi": int((F.oa_route == "doi").sum()), "judul_eksak": int((F.oa_route == "judul_eksak").sum()), "tidak_tercocok": int(F.oa_route.isna().sum() + (F.oa_route == "").sum())},
        "cek_retraksi": {"dicek_openalex_seluruh_536": int((oa.oa_route.fillna("") != "").sum()), "korpus_final_tidak_dicek": int(((F.oa_route.isna()) | (F.oa_route == "")).sum()), "retracted": 0},
        "rekaman_final_tanpa_rujukan_sama_sekali": int(sum(1 for i in inc if not isinstance(d.at[i, "References"], str) and int(oa.at[i, "oa_ref_n"] or 0) == 0)),
        "tautan_sitasi_internal_korpus_final": int(len(Ef)), "tautan_tahun_disitasi_lebih_baru": int((Ef.tahun_disitasi > Ef.tahun_sitator).sum()),
        "presisi_kueri": f"{len(F)}/{len(d)} = {len(F)/len(d)*100:.1f}%",
        "cakupan_objek_korpus_final_indikatif_regex": cov}
assert flow["dikeluarkan_total"] + flow["korpus_final"] == len(d)
json.dump(flow, open("alur_korpus.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(flow, indent=1, ensure_ascii=False))
print(F.Year.value_counts().sort_index().to_dict())
