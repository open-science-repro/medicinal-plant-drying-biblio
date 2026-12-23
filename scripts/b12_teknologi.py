"""RQ2 deskriptif: teknologi x periode, label final x periode, klaster x label final, kappa label. Kamus ditulis sebelum frekuensinya dilihat."""
import sys; sys.path.insert(0, "skrip"); from inti import *; from sklearn.metrics import cohen_kappa_score
T = {"convective": r"hot[- ]air|convecti|tray dr|cabinet dr|oven|fluidi[sz]ed|air[- ]dr(?:y|ied)|tunnel dr",
 "solar": r"solar|photovoltaic", "open_sun_shade": r"(?:open[- ])?sun[- ]?dr|open sun|shade", "heat_pump": r"heat[- ]pump|dehumidif",
 "microwave": r"microwave", "infrared": r"infra[- ]?red", "freeze": r"freeze[- ]?dr|lyophili|freeze[- ]and|freeze,", "vacuum": r"vacuum"}
HYB = r"hybrid|infrared[- ](?:assisted|convecti|hot)|microwave[- ](?:assisted|convecti|vacuum|hot)|(?:heat[- ]pump|solar|ultrasound|ultrasonic|vacuum|desiccant|biomass|gas|electric\w*)[- ](?:assisted)|combined (?:\w+[- ]){0,3}dr|combination (?:\w+[- ]){0,3}dr"
P = [(2000, 2010), (2011, 2015), (2016, 2020), (2021, 2026)]; O = {}
L = pd.read_csv("label_final/final.csv").set_index("id"); 
def wil(k, n, z=1.959964):
    p = k / n; d = 1 + z*z/n; c = p + z*z/(2*n); h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n)); return [round(100*(c-h)/d, 1), round(100*(c+h)/d, 1)]
for kp in ("utama", "gabungan"):
    G, R, C = muat(kp); G = G.drop(columns=["tema", "tema_judul"]); G["final"] = G.id.map(L.label_utama)
    for x in ("kinetika", "energi", "mutu"): G["ya_" + x] = G.id.map(L[x]).eq("ya")
    X = (G.Title + " . " + G.Abstract.fillna("") + " . " + G["Author Keywords"].fillna("")).str.lower(); X = X.str.replace(r"convective heat transfer|convective mass transfer|convection heat transfer|(?:fourier[- ]transform|near|mid|attenuated total reflectance)[- ]?(?:\w+[- ])?infra[- ]?red|infra[- ]?red (?:\(?\w+\)? )?(?:spectr|thermogra|analys)\w*|ft-?ir\b", " ", regex=True)
    for k, p in T.items(): G["t_" + k] = X.str.contains(p, regex=True)
    G["t_hybrid"] = X.str.contains(HYB, regex=True); tk = ["t_" + k for k in T] + ["t_hybrid"]; G["t_none"] = ~G[tk].any(axis=1); per = pd.cut(G.Year.astype(int), [1999, 2010, 2015, 2020, 2026], labels=[f"{a}-{b}" for a, b in P])
    o = dict(n=len(G), n_periode=per.value_counts().sort_index().to_dict()); o["teknologi"] = {t[2:]: dict(total=int(G[t].sum()), persen=round(100*G[t].mean(), 1), periode={q: dict(k=int(g[t].sum()), n=len(g), persen=round(100*g[t].mean(), 1), wilson95=wil(int(g[t].sum()), len(g))) for q, g in G.groupby(per, observed=True)}) for t in tk + ["t_none"]}
    o["teknologi_x_dilaporkan"] = {t[2:]: {x: round(100*G.loc[G[t], "ya_"+x].mean(), 1) for x in ("kinetika", "energi", "mutu")} for t in tk}
    o["label_x_periode"] = {q: g.final.value_counts().to_dict() for q, g in G.groupby(per, observed=True)}; o["label_x_tahun"] = {int(y): g.final.value_counts().to_dict() for y, g in G.groupby(G.Year.astype(int))}
    o["dilaporkan_x_periode"] = {q: {x: dict(k=int(g["ya_"+x].sum()), persen=round(100*g["ya_"+x].mean(), 1), wilson95=wil(int(g["ya_"+x].sum()), len(g))) for x in ("kinetika", "energi", "mutu")} | {"energi_dan_mutu": dict(k=int((g.ya_energi & g.ya_mutu).sum()), persen=round(100*(g.ya_energi & g.ya_mutu).mean(), 1), wilson95=wil(int((g.ya_energi & g.ya_mutu).sum()), len(g))), "mutu_di_antara_energi": dict(k=int((g.ya_energi & g.ya_mutu).sum()), n=int(g.ya_energi.sum()), persen=round(100*(g.ya_energi & g.ya_mutu).sum()/g.ya_energi.sum(), 1), wilson95=wil(int((g.ya_energi & g.ya_mutu).sum()), int(g.ya_energi.sum())))} for q, g in G.groupby(per, observed=True)}
    m = pd.read_csv(f"hasil/keanggotaan_{kp}.csv").set_index("id").klaster; G["kl"] = G.id.map(m); o["klaster_x_label"] = {int(k): dict(n=len(g), tahun_median=int(g.Year.median()), **g.final.value_counts().to_dict(), teknologi={t[2:]: round(100*g[t].mean()) for t in tk}) for k, g in G.groupby("kl")}
    s = G["Source title"].str.strip().value_counts(); o["n_jurnal_satu_artikel"] = int((s == 1).sum()); o["porsi_10_jurnal_%"] = round(100*s.head(10).sum()/len(G), 1); o["tanpa_abstrak"] = int(G.Abstract.isna().sum()); O[kp] = o
    if kp == "utama": G.sample(40, random_state=3)[["id", "Title", "Abstract"] + tk + ["t_none"]].to_pickle("hasil/cek_teknologi_sampel.pkl")
a, b = (pd.read_csv(f"pengode_label/tema_pengode{i}.csv") for i in (1, 2)); k = a.columns[0]; M = a.merge(b, on=k); x, y = M.label_utama_x.to_numpy(), M.label_utama_y.to_numpy(); rg = np.random.default_rng(1); bb = [cohen_kappa_score(x[i], y[i]) for i in (rg.integers(0, len(x), len(x)) for _ in range(5000))]
O["keandalan"] = dict(n=len(M), setuju=int((x == y).sum()), kappa=round(cohen_kappa_score(x, y), 3), kappa95=[round(float(q), 3) for q in np.percentile(bb, [2.5, 97.5])], **{c: round(cohen_kappa_score(M[c+"_x"], M[c+"_y"]), 3) for c in ("kinetika", "energi", "mutu", "mutu_bioaktif")})
json.dump(O, open("hasil/teknologi_dan_label.json", "w"), indent=1, default=lambda v: v.item(), ensure_ascii=False); print(json.dumps(O["utama"], ensure_ascii=False, default=str)); print(O["keandalan"]); print(json.dumps({k: v for k, v in O["gabungan"].items() if k in ("label_x_periode", "tanpa_abstrak")}, default=str))
