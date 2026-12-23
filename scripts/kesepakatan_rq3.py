"""Kesepakatan dua pengode RQ3 (dihitung sebelum ajudikasi).
Pakai: python kesepakatan_rq3.py [folder_pengodean] [folder_keluaran]
Hanya membaca lembar pengode. Berhenti bila daftar studi atau kode kedua lembar berbeda.
Ukuran per kode ditetapkan sebelum lembar utama dibaca:
  ordinal (E1, E8, K)  kappa berbobot linear (utama) dan kuadratik
  angka (A8 B2 B12 C7) persentase cocok; rincian B6 B7 C1 C5 D2: persentase himpunan angka sama
  majemuk              persentase himpunan sama, rerata Jaccard, kappa dengan himpunan sebagai kategori
  lainnya              persentase cocok dan kappa Cohen
Persentase juga dihitung tanpa pasangan yang keduanya TL/TB, karena TB bersyarat otomatis menaikkan kesepakatan."""
import csv, json, re, sys, unicodedata
from collections import Counter
from pathlib import Path

INTI = "B5 B8 B11 C1 C5 D2 E1 E8 F1 K P2".split()
ORD = {"E1": ["0", "1", "2"], "E8": ["0", "1", "2", "3"], "K": ["K0", "K1", "K2", "K3", "K4"]}
ANGKA = ["A8", "B2", "B12", "C7"]
RINCI = ["B6", "B7", "C1", "C5", "D2"]
MAJEMUK = ["A1", "A3", "A6", "B3", "B4", "B11", "C2", "D1", "D4", "E2", "E3", "F2", "P2", "P3"]
KOSONG = {"tl", "tb"}
SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")

def norm(s):
    s = unicodedata.normalize("NFC", s or "").strip().lower().replace("–", "-").replace("—", "-").replace("_", " ")
    return re.sub(r"\s+", " ", s).strip(" .;")

def himpunan(s):
    return frozenset(x for x in (norm(p) for p in re.split(r"[,;](?!\d)", s or "")) if x)

def angka(s):
    s = norm(s).translate(SUP).replace("−", "-")
    s = re.sub(r"\s*[x×·]\s*10\s*\^?\s*\(?(-?\d+)\)?", r"e\1", s)
    s = re.sub(r"(?<=\d),(?=\d)", ".", s)
    return frozenset(round(float(x), 15) if abs(float(x)) > 1e-12 else float(f"{float(x):.6g}")
                     for x in re.findall(r"(?<![a-z\d.])\d+(?:\.\d+)?(?:e-?\d+)?", s))

def kappa(x, y, urut=None, pangkat=1):
    n = len(x)
    if not n: return None
    kat = urut or sorted(set(x) | set(y), key=str)
    i = {k: j for j, k in enumerate(kat)}; m = max(len(kat) - 1, 1)
    d = (lambda a, b: (abs(i[a] - i[b]) / m) ** pangkat) if urut else (lambda a, b: float(a != b))
    cx, cy = Counter(x), Counter(y)
    e = sum(cx[a] * cy[b] * d(a, b) for a in cx for b in cy) / n**2
    return None if e == 0 else round(1 - sum(map(d, x, y)) / n / e, 3)

def persen(v): return None if not v else round(100 * sum(v) / len(v), 1)

def baca(f):
    with open(f, encoding="utf-8-sig", newline="") as h: R = list(csv.DictReader(h))
    O = {}
    for r in R:
        k = (r["id"].strip(), r["kode"].strip())
        if k in O: sys.exit(f"{f}: baris ganda {k}")
        O[k] = r
    return O

def hitung(A, B):
    if set(A) != set(B): sys.exit(f"Daftar studi/kode berbeda: {sorted(set(A) ^ set(B))[:10]}")
    kode = list(dict.fromkeys(k for _, k in A)); hasil, beda = [], []
    for c in kode:
        K = [s for s, k in A if k == c]
        isi = [s for s in K if norm(A[s, c]["nilai"]) and norm(B[s, c]["nilai"])]
        x, y = [A[s, c]["nilai"] for s in isi], [B[s, c]["nilai"] for s in isi]
        q = dict(kode=c, inti=c in INTI, n_studi=len(K), n_terisi_keduanya=len(isi))
        f = himpunan if c in MAJEMUK else (lambda s: norm(s))
        if c in ANGKA:  # angka dan satuan massa harus sama
            f = lambda s: (angka(s), frozenset(re.findall(r"\b(?:kg|mg|g|ton)\b", norm(s)))) if angka(s) else norm(s)
        X, Y = [f(v) for v in x], [f(v) for v in y]; ya = [a == b for a, b in zip(X, Y)]
        q["persen_cocok"] = persen(ya)
        aktif = [j for j in range(len(isi)) if not (norm(x[j]) in KOSONG and norm(y[j]) in KOSONG)]
        q["n_tanpa_TL_TB_bersama"] = len(aktif); q["persen_cocok_tanpa_TL_TB_bersama"] = persen([ya[j] for j in aktif])
        if c in ORD:
            u = {norm(v): v for v in ORD[c]}; o = [j for j in range(len(isi)) if X[j] in u and Y[j] in u]
            U, V, L = [X[j] for j in o], [Y[j] for j in o], [norm(v) for v in ORD[c]]
            q.update(ukuran="kappa berbobot linear", n_kappa=len(o), kappa=kappa(U, V, L), kappa_kuadratik=kappa(U, V, L, 2))
        elif c in ANGKA: q["ukuran"] = "persentase (angka)"
        else:
            q.update(ukuran="kappa Cohen", n_kappa=len(isi), kappa=kappa(X, Y))
            if c in MAJEMUK:
                q["ukuran"] = "himpunan sama + Jaccard"
                q["jaccard_rerata"] = round(sum(len(a & b) / len(a | b) if a | b else 1 for a, b in zip(X, Y)) / len(X), 3) if X else None
        if c in RINCI:
            r = [(angka(A[s, c]["rincian"]), angka(B[s, c]["rincian"])) for s, a, b in zip(isi, X, Y) if a == b == "dilaporkan"]
            q["n_rincian_angka"] = len(r); q["persen_rincian_angka_sama"] = persen([a == b for a, b in r])
            for s, a, b in zip(isi, X, Y):
                if a == b == "dilaporkan" and angka(A[s, c]["rincian"]) != angka(B[s, c]["rincian"]):
                    beda.append(dict(id=s, kode=c, kolom="rincian", pengode1=A[s, c]["rincian"], pengode2=B[s, c]["rincian"]))
        for s, a, b, t in zip(isi, x, y, ya):
            if not t: beda.append(dict(id=s, kode=c, kolom="nilai", pengode1=a, pengode2=b))
        hasil.append(q)
    return hasil, beda

def lembar2(a, b):
    """Kondisi tidak dipasangkan (urutannya bisa berbeda); dibandingkan per studi."""
    def ringkas(f):
        O = {}
        with open(f, encoding="utf-8-sig", newline="") as h:
            for r in csv.DictReader(h):
                if not norm(r["kondisi"]): continue
                q = O.setdefault(r["id"].strip(), dict(n=0, G1=False, G2=False, G3=False, G4=False)); q["n"] += 1
                for g in ("G1_energi_spesifik", "G2_energi_lain", "G3_senyawa_tunggal", "G4_golongan_aktivitas"):
                    q[g[:2]] |= norm(r[g]).startswith("ya")
        return O
    A, B = ringkas(a), ringkas(b); S = sorted(set(A) & set(B))
    return dict(n_studi=len(S), hanya_satu_pengode=sorted(set(A) ^ set(B)), persen_jumlah_kondisi_sama=persen([A[s]["n"] == B[s]["n"] for s in S]),
                **{f"persen_{g}_ada_sama": persen([A[s][g] == B[s][g] for s in S]) for g in ("G1", "G2", "G3", "G4")})

if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    P = Path(sys.argv[1]) if len(sys.argv) > 1 else here.parent / "04_pengodean"
    Q = Path(sys.argv[2]) if len(sys.argv) > 2 else here / "kesepakatan"
    A, B = (baca(P / f"pengode{i}" / "utama_lembar1.csv") for i in (1, 2))
    lengkap = {s for s, _ in A} - {s for (s, k) in A if not norm(A[s, k]["nilai"]) or not norm(B.get((s, k), {}).get("nilai", ""))}
    sebagian = sorted({s for (s, k) in list(A) + list(B) if s not in lengkap and (norm(A.get((s, k), {}).get("nilai", "")) or norm(B.get((s, k), {}).get("nilai", "")))})
    if not lengkap: sys.exit("Belum ada studi yang lengkap diisi kedua pengode.")
    f = lambda D: {k: v for k, v in D.items() if k[0] in lengkap}
    hasil, beda = hitung(f(A), f(B)); Q.mkdir(parents=True, exist_ok=True)
    json.dump(dict(studi_lengkap=sorted(lengkap), studi_terisi_sebagian_tidak_dihitung=sebagian, per_kode=hasil,
                   lembar2=lembar2(P / "pengode1" / "utama_lembar2.csv", P / "pengode2" / "utama_lembar2.csv")),
              open(Q / "kesepakatan_rq3.json", "w"), ensure_ascii=False, indent=1)
    with open(Q / "beda_untuk_ajudikasi.csv", "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, ["id", "kode", "kolom", "pengode1", "pengode2"]); w.writeheader(); w.writerows(beda)
    print("studi lengkap:", len(lengkap), "| terisi sebagian:", sebagian, "| beda:", len(beda))
    for q in hasil: print(q["kode"], "*" if q["inti"] else " ", q["persen_cocok"], q.get("kappa"), q.get("jaccard_rerata", ""))
