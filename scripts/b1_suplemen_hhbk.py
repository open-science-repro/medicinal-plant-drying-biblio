import sys, re, json, os, urllib.request, urllib.parse, pandas as pd
sys.path.insert(0, "skrip"); from oa_client import get
S = open("../01_kueri/kueri_suplemen_hhbk.md").read().split("```")[1].strip()
# --- Scopus attempt
try:
    n = None
    u = "https://api.elsevier.com/content/search/scopus?" + urllib.parse.urlencode({"query": S, "count": 1})
    r = urllib.request.urlopen(urllib.request.Request(u, headers={"X-ELS-APIKey": os.environ.get("SCOPUS_API_KEY", ""), "Accept": "application/json"}), timeout=60)
    n = json.load(r)["search-results"]["opensearch:totalResults"]; print("Scopus hits:", n)
except Exception as e: print("Scopus:", type(e).__name__, getattr(e, "code", ""))
q = lambda xs: "(" + " OR ".join(f'"{x}"' if " " in x or "-" in x else x for x in xs) + ")"
DRY = "drying dryer dryers drier dried dehydration dehydrated dehydrating".split()
MAT = ["non-timber forest","non-wood forest","forest product","forest products","wild","agarwood","gaharu","aquilaria","gyrinops","cinnamon","cinnamomum","bamboo","rattan","eucalyptus","neem","azadirachta","moringa","bay leaf","bay leaves","laurel","laurus","bark","resin","gum","latex","cork","matsutake","boletus","chanterelle","chanterelles","truffle","truffles","morel","morels","acorn","acorns","pine nut","pine nuts","pine needle","pine needles","juniper","rosehip","rosehips","rose hip","rose hips","sea buckthorn","seabuckthorn","hawthorn","elderberry","elderberries","baobab","shea","mahua","ginkgo","linden","sumac","carob"]
KIN = ["drying kinetics","drying kinetic","drying characteristics","drying characteristic","drying behavior","drying behaviour","thin layer","effective diffusivity","moisture diffusivity","activation energy","energy consumption","solar dryer","solar dryers","heat pump","hybrid dryer","drying model","drying models","mathematical model","mathematical models","mathematical modeling","mathematical modelling"]
SEL = "id,doi,title,publication_year,type,language,is_retracted,cited_by_count,referenced_works,authorships,primary_location,abstract_inverted_index,keywords,indexed_in"
W = {}
for k in range(0, len(MAT), 18):
    cur = "*"
    while cur:
        r = get("works", {"filter": f"title.search:{q(DRY)} AND {q(MAT[k:k+18])},title_and_abstract.search:{q(KIN)},publication_year:2000-2026,type:article|review,language:en,primary_location.source.type:journal", "per-page": 200, "cursor": cur, "select": SEL})
        for w in r["results"]: W[w["id"]] = w
        cur = r["meta"].get("next_cursor") if r["results"] else None
    print(k, len(W), r["meta"]["count"])
json.dump(W, open("suplemen_hhbk_openalex_mentah.json", "w"))
