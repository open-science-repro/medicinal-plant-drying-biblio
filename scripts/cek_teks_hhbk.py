"""Ketersediaan teks untuk calon studi inti HHBK (permintaan HEAD saja, tidak mengunduh)."""
import os, base64, time, urllib.request, urllib.error, pandas as pd, json, sys
sys.path.insert(0, "../02_korpus/skrip"); from oa_client import get
G = pd.read_csv("../02_korpus/korpus_kanonis_610_20261213.csv", low_memory=False); H = G[G.hhbk.notna() & G.DOI.notna() & ~G.objek_bahan].copy()
C = pd.read_csv("../02_korpus/sitasi_internal_gabungan.csv"); H["disitasi_korpus"] = H.id.map(C.disitasi.value_counts()).fillna(0).astype(int)
H = H.assign(u=(H.hhbk == "H1").astype(int)).sort_values(["u", "disitasi_korpus"], ascending=False); must = "S233 S178 S011 S143 S155 S082 S205 S203 S064 S020 S092 S054 S111 S207 S106 S109 S140 M519 M502 M174 M133 M454 S045 S046 S166 S112 S154".split()
H = H[H.id.isin(must)]; U, Pw = os.environ.get("ULP_USER", ""), os.environ.get("ULP_PASS", ""); print("kredensial proksi", bool(U and Pw))
au = "Basic " + base64.b64encode(f"{U}:{Pw}".encode()).decode()
def cek(doi):
    try: r = urllib.request.urlopen(urllib.request.Request("https://labs.marewai.com/pdf/" + doi, method="HEAD", headers={"Authorization": au}), timeout=60); return f"{r.status} cached"
    except urllib.error.HTTPError as e: return f"{e.code} {e.headers.get('X-Reason', '')}"
    except Exception as e: return type(e).__name__
W = {w["doi"].replace("https://doi.org/", "").lower(): w.get("best_oa_location") for w in get("works", {"filter": "doi:" + "|".join(H.DOI.str.lower()), "per-page": 100, "select": "doi,best_oa_location"})["results"]}
H["oa_pdf"] = [bool((W.get(d.lower()) or {}).get("pdf_url")) for d in H.DOI]; H["oa"] = [W.get(d.lower()) is not None for d in H.DOI]
H["proksi"] = [(time.sleep(.5), cek(d))[1] for d in H.DOI]
H[["id", "hhbk", "label", "hhbk_spesies", "Year", "Title", "DOI", "disitasi_korpus", "oa", "oa_pdf", "proksi"]].to_csv("../04_studi_inti/calon_hhbk.csv", index=False); print(H[["id", "hhbk", "hhbk_spesies", "Year", "Title", "DOI", "disitasi_korpus", "oa", "oa_pdf", "proksi"]].to_string(max_colwidth=60))
