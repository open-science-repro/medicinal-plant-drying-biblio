"""Menerapkan aturan_pemilihan_studi_inti.md. Pembacaan abstrak dicatat di kamus di bawah."""
import pandas as pd
P=pd.read_pickle('../03_analisis/hasil/pemilihan_dasar.pkl')
mp=pd.read_csv('../03_analisis/hasil/mainpath_utama.csv',index_col=0); P['jalur']=P.index.map(mp.stabil_kr)
BATAS=5
BAHAN={'M150':'mint','M500':'mint','M429':'mint;timi','M519':'salam','M521':'mint','M517':'mint','M520':'mint;kemangi;peterseli','M503':'mint','M065':'jahe hitam','M502':'salam','M392':'kunyit hitam','M401':'kelor','M019':'jahe','M512':'mint','M211':'stevia','M217':'kemangi','M101':'rosmarin','M525':'jahe','S207':'eukaliptus','S178':'rebung','S200':'rebung','S083':'kantarel','S092':'boletus','S233':'gaharu','S295':'araucaria','M163':'kunyit','M535':'jahe;kunyit;tinospora','M207':'kunyit','M515':'kunyit','M013':'mint','M050':'mint','M130':'kemangi','M136':'kunyit','M135':'kunyit','M362':'kunyit','M201':'stevia','M383':'jahe','M400':'jahe;cabai','M370':'temu putih','M507':'mint;peterseli','M156':'kunyit'}
# dibaca dari abstrak
DUA_SUMBER=['M163','M535','M207','M515','M050','M130']; KENDALI=['M013','M130']
# syarat tunggal: energi spesifik (energi per massa) dilaporkan di abstrak; efisiensi termal dan eksergi tidak dihitung
ENERGI=['M362','M383','M400','M370','M507','M260','M050','M396','M387','M447','M238']
JAMUR_HUTAN=['S083','S092','S054','S022','S126','S027','S080','S089']
pilih=[]; alasan={}
def jml(): 
    h={}
    for i in pilih:
        for b in BAHAN[i].split(';'): h[b]=h.get(b,0)+1
    return h
def muatkah(i,batas=BATAS): h=jml(); return all(h.get(b,0)<batas for b in BAHAN[i].split(';'))
def ambil(i,l): pilih.append(i); alasan[i]=l
art=(P['Document Type']=='Article')&P.Abstract.notna()
for i in P[art&(P.jalur>=.85)].sort_values(['jalur','dalam492'],ascending=False).index:
    if muatkah(i,3) and len(pilih)<6: ambil(i,f'A jalur utama, kestabilan {P.jalur[i]:.2f}')
uk=P.klaster492.value_counts()
for k in sorted(c for c in uk.index if c>=0 and uk[c]>=10):
    for i in P[art&(P.klaster492==k)&~P.index.isin(pilih)].sort_values(['dalam492','kekuatan_kopling'],ascending=False).index:
        if muatkah(i): ambil(i,f'B puncak klaster {int(k)} (n={uk[k]})'); break
urut=lambda d,kol: d.sort_values(kol,ascending=False).index
J=P.Title+' '+P.Abstract.fillna(''); H=art&(P.hhbk=='H1')&~P.objek_bahan.astype(bool)
for nama,m in {'eukaliptus':J.str.contains('Eucalyptus'),'rebung':J.str.contains('bamboo',case=False),'jamur hutan':P.index.isin(JAMUR_HUTAN),'gaharu':J.str.contains('agarwood',case=False),'biji Araucaria':J.str.contains('Araucaria')}.items():
    ambil(urut(P[H&m],['dalam610','kopl610'])[0],f'C HHBK H1: {nama}')
hib=urut(P[art&P.index.isin(DUA_SUMBER+KENDALI)],['dalam492','kekuatan_kopling'])
for i in [x for x in hib if x not in pilih and muatkah(x)][:2]: ambil(i,'C hibrida')
ambil([x for x in hib if x in KENDALI and x not in pilih and muatkah(x)][0],'C hibrida dengan kendali aktif')
e={}
for i in urut(P[art&P.index.isin(ENERGI)],['dalam492','kekuatan_kopling']):
    if len(e)==3: break
    b=BAHAN[i].split(';')
    if len(e)<3 and i not in pilih and muatkah(i) and all(sum(x in v for v in e.values())<2 for x in b): ambil(i,'C energi'); e[i]=b
assert len(pilih)==len(set(pilih))==25, pilih
cad={'M517':'cadangan kinetika/jalur utama','S200':'cadangan HHBK H1','M207':'cadangan hibrida','M370':'cadangan energi','M156':'cadangan mutu bioaktif'}
assert max(jml().values())<=BATAS
o=P.loc[pilih+list(cad),['Title','Year','Source title','DOI','hhbk','klaster492','jalur','dalam492','dalam610','kopl610','sitasi_openalex']].copy()
o.insert(0,'status',['inti']*25+['cadangan']*5); o.insert(1,'dasar',[alasan.get(i,cad.get(i)) for i in o.index])
o.insert(2,'bahan',[BAHAN[i] for i in o.index]); 
o.to_csv('studi_inti_25_plus_5.csv'); print(o[['status','dasar','bahan','Year','hhbk','dalam492','dalam610','Title']].to_string(max_colwidth=62)); print(jml()); print(o[o.status=='inti'].Year.describe()); print(o[o.status=='inti'].hhbk.value_counts())
