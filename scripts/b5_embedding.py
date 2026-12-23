"""Embedding judul + abstrak, satu kali per model. Berkas vektor yang sudah ada tidak dihitung ulang."""
import os, sys, json, hashlib, urllib.request, numpy as np, pandas as pd
G = pd.read_csv("../02_korpus/korpus_kanonis_610_20261213.csv", low_memory=False); assert len(G) == 610
import re; bersih = lambda a: re.sub(r"(?i)\s*(©|copyright).*$", "", str(a)) if isinstance(a, str) else ""
T = [(t + ". " + bersih(a)).strip() for t, a in zip(G.Title, G.Abstract)]; os.makedirs("embedding", exist_ok=True)
for m, f in (("qwen/qwen3-embedding-8b", "qwen3_8b"), ("google/gemini-embedding-2", "gemini_2")):
    o = f"embedding/{f}.npy"
    if os.path.exists(o): print(f, "sudah ada"); continue
    V, cost, tok, served = [], 0, 0, set(); part = f"embedding/{f}_sebagian.npy"
    if os.path.exists(part): V = np.load(part).tolist()
    for k in range(len(V), 610, 30):
        r = urllib.request.Request("https://openrouter.ai/api/v1/embeddings", json.dumps({"model": m, "input": T[k:k+30], "encoding_format": "float"}).encode(), {"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"], "Content-Type": "application/json"})
        try: j = json.load(urllib.request.urlopen(r, timeout=180))
        except urllib.error.HTTPError as e: sys.exit(f"BERHENTI {m}: HTTP {e.code} {e.read()[:200]}")
        if "data" not in j: sys.exit(f"BERHENTI {m}: {str(j)[:300]}")
        d = sorted(j["data"], key=lambda x: x["index"]); assert len(d) == len(T[k:k+30]); V += [x["embedding"] for x in d]; np.save(part, np.array(V, dtype=np.float32)); u = j.get("usage", {}); cost += u.get("cost") or 0; tok += u.get("total_tokens") or 0; served.add(j.get("model"))
    V = np.array(V, dtype=np.float32); assert V.shape[0] == 610 and np.isfinite(V).all(); np.save(o, V); os.remove(part)
    json.dump(dict(model=m, dilayani=sorted(map(str, served)), dimensi=V.shape[1], token=tok, biaya_usd=cost, id=G.id.tolist(), sha256_teks=hashlib.sha256("\n".join(T).encode()).hexdigest(), hanya_judul=int(G.Abstract.isna().sum())), open(f"embedding/{f}.json", "w")); print(m, served, V.shape, tok, round(cost, 4))
