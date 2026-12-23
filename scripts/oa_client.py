"""Minimal OpenAlex client: keys from environment, failover on 429/403; never logs keys or URLs."""
import os, time, json, urllib.request, urllib.parse, urllib.error

KEYS = [os.environ[k] for k in sorted(os.environ) if k.startswith("OPENALEX") and "KEY" in k and os.environ[k]]
_i = 0

def get(path, params):
    global _i
    for attempt in range(len(KEYS) * 3 + 3):
        p = dict(params)
        if KEYS:
            p["api_key"] = KEYS[_i % len(KEYS)]
        url = "https://api.openalex.org/" + path + "?" + urllib.parse.urlencode(p)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "biblio-client/1.0"}), timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 403, 401):
                _i += 1; time.sleep(1.5); continue
            if e.code >= 500:
                time.sleep(3); continue
            raise RuntimeError(f"HTTP {e.code} on {path}")
        except Exception:
            time.sleep(3)
    raise RuntimeError("OpenAlex: retries exhausted")
