"""Pencocokan bahan/spesies: satu nama baku per bahan, batas kata di kedua sisi. Judul dulu; abstrak hanya bila judul tidak menyebut bahan."""
import re
S = {
"jahe": "gingers?|zingiber offici[a-z]+", "kunyit": "turmeric|curcuma longa|curcuma longo|curcumin(?:oids?)?", "kunyit hitam": "black turmeric|curcuma caesia", "jahe mangga": "mango ginger|curcuma amada", "temu mangga": "curcuma mangga", "temu putih": "curcuma zedoaria|zedoary", "temulawak": "curcuma xanthorrhiza|curcuma zanthorrhiza|temulawak", "houttuynia": "houttuynia", "bangle": "zingiber (?:montanum|cassumunar)|cassumunar ginger|plai", "inula": "inula", "echium": "echium", "sam cau": "curculigo", "paramignya": "paramign?[yi]a", "curcuma tak rinci": "curcuma", "jahe hitam": "black ginger|kaempferia parviflora", "kencur": "kaempferia galanga",
"mint": "mints?|mentha|menthe|peppermint|spearmint|pennyroyal", "mint meksiko": "mexican mint|plectranthus", "kemangi": "basils?|ocimum|scent leaves|tulsi", "serai": "lemon ?grass|cymbopog[oa]n", "kelor": "moringa|drumstick", "ginseng": "ginsengs?|panax", "ginseng brasil": "pfaffia|brazilian ginseng",
"stevia": "stevia|steviol", "timi": "thymes?|thymus", "rosmarin": "rosemary|rosmarinus", "sage": "sage|salvia officinalis", "danshen": "dan ?sam|salvia miltiorrhiza|danshen", "mimba": "neem|azadirachta", "pegaga": "centella|pegaga|gotu kola", "sambiloto": "andrographis", "salam laurus": "bay lea(?:f|ves)|bay laurel|laurel (?:leaves|berry|fruits?)|laurus",
"kayu manis": "cinnamon|cinnamomum", "sirsak": "annona muricata|soursop", "artichoke": "artichokes?|cynara", "passiflora": "passiflora|passion ?flower", "gymnema": "gymnema", "xymalos": "xymalos", "akebia": "akebia", "paris": "paris polyphylla", "tinospora": "tinospora|guduchi|giloy", "callisia": "callisia", "costus": "costus", "acorus": "acorus", "etlingera": "etlingera", "tithonia": "tithonia", "limnophila": "limnophila|rice paddy herb",
"oregano": "oreganos?|origanum", "marjoram": "marjoram|majorana", "peterseli": "parsley|petroselinum", "ketumbar": "coriander|coriandrum|cilantro", "adas sowa": "dill|anethum", "adas": "fennel|foeniculum", "savory": "savory|satureja", "lavender": "lavenders?|lavandula", "kamomil": "cham+omile|matricaria", "lemon balm": "lemon balm|melissa", "verbena": "verbena|lippia|aloysia", "jelatang": "nettles?|urtica", "kelabat": "fenugreek|trigonella", "seledri": "celery|apium", "krokot": "purslane|portulaca", "adulsa": "adulsa|vasaka|adhatoda", "ashwagandha": "ashwagandha|withania", "shatavari": "shatavari|asparagus (?:root|racemosus)|asparagus", "tapak dara": "sadabahar|catharanthus", "cabai": "chil+i(?:es)?|capsicum|pepper(?! ?mint)", "aligator pepper": "alligator pepper|aframomum", "lengkuas": "galangal|alpinia", "jeruk purut": "kaffir lime|citrus hystrix", "ekinasea": "echinacea", "calendula": "calendula|marigold", "kembang sepatu": "hibiscus|rosell[ea]", "teh": "camellia sinensis|green tea leaves", "bawang putih": "garlic|allium sativum", "allium liar": "allium roseum|allium ursinum", "thunbergia": "thunbergia|laurel clock vine", "kapulaga": "cardamoms?|elettaria|amomum", "licorice": "licorice|liquorice|glycyrrhiza", "astragalus": "astragalus", "safron": "saffron|crocus", "cistus": "cistus", "artemisia": "artemisia|wormwood|tarragon", "hisop": "hyssop|hyssopus", "goji": "goji|wolfberr(?:y|ies)|lycium", "lidah buaya": "aloe", "valerian": "valerian(?:a)?", "dandelion": "dandelion|taraxacum", "jamur reishi": "ganoderma", "betel": "betel|piper betle", "pandan": "pandan(?:us)?", "jasmine": "jasmin(?:e|um)", "krisan": "chrysanthemums?", "mulberi": "mulberry|morus",
"rebung": "bamboo(?: \\([^)]*\\))? shoots?|shoots? of bamboo|bamboo slices", "bambu": "bamboos?|bambusa|dendrocalamus|phyllostachys", "rosehip": "rose ?hips?|rosa (?:canina|eglanteria|pimpinellifolia|spp)", "sea buckthorn": "sea ?buckthorns?|hippophae", "hawthorn": "hawthorns?|crataegus", "ginkgo": "ginkgo", "linden": "linden|tilia", "karob": "carob|ceratonia", "gabus": "cork|quercus suber", "truffle": "truffles?|terfezia|tuber melanosporum", "matsutake": "matsutake", "boletus": "boletus", "chanterelle": "chanterelles?|cantharellus", "eukaliptus": "eucalyptus", "juniper": "junipers?|juniperus", "gaharu": "agarwood|aquilaria", "shea": "shea|vitellaria", "cherry laurel": "cherry laurel|laurocerasus", "pinus": "pine nuts?|pinus|araucaria", "acorn": "acorns?", "arjuna": "terminalia", "stroberi liar": "fragaria|wild strawberr(?:y|ies)", "blueberry": "blueberr(?:y|ies)|vaccinium", "zaitun": "olive leaves|olea", "karet": "hevea|rubber", "selada liar": "lactuca|wild lettuce", "pare": "bitter gourd|momordica",
}
P = {k: re.compile(r"(?<![a-z])(?:" + v + r")(?![a-z])") for k, v in S.items()}
KHUSUS = {"curcuma tak rinci": ["kunyit", "kunyit hitam", "jahe mangga", "temu mangga", "temu putih", "temulawak"], "jahe": ["jahe mangga", "jahe hitam", "bangle"], "kunyit": ["kunyit hitam"], "mint": ["mint meksiko"], "ginseng": ["ginseng brasil"], "salam laurus": ["thunbergia", "cherry laurel"]}
def cari(t):
    t = " " + re.sub(r"(?:©|copyright).*$", "", str(t).lower()).replace("fish mint", "houttuynia") + " "; h = {k for k, p in P.items() if p.search(t)}
    for umum, kh in KHUSUS.items():
        if umum in h:
            u = t
            for k in kh: u = P[k].sub(" ", u)
            if not P[umum].search(u): h.discard(umum)
    if "rebung" in h: h.discard("bambu")
    return h
def deteksi(judul, abstrak):
    h = cari(judul)
    if h == {"curcuma tak rinci"} and isinstance(abstrak, str):
        a = {x for x in cari(abstrak) if x in KHUSUS["curcuma tak rinci"]}
        if a: return a, "abstrak"
    if h: return h, "judul"
    h = cari(abstrak) if isinstance(abstrak, str) else set()
    return h, "abstrak" if h else "tidak ada"
