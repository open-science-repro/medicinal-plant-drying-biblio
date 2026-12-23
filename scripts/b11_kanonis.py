"""Menyatukan hasil model nol label final dan menerapkan aturan simpulan terkunci."""
import json,pandas as pd,math
r=lambda f: json.load(open(f'hasil/nol/{f}.json'))
O=dict(dibuat='2026-12-13',rancangan=['rancangan_model_nol.md','rancangan_dokumen_campuran.md'],label='pengode_label/tema_final.csv',
 utama_492=r('b2_utama_final'),kepekaan_610=r('b2_gabungan_final'),kepekaan_595_tanpa_bahan=r('b2_gabungan_tanpa_bahan_final'),kepekaan_pengode1_sampel=r('b2_utama_pengode1_sampel'),kepekaan_pengode2_sampel=r('b2_utama_pengode2_sampel'),dokumen_campuran_492=r('b10_utama'),dokumen_campuran_610=r('b10_gabungan'))
S={}
for p in ('energi-mutu','kinetika-energi','kinetika-mutu'):
    c=[O['utama_492'][u]['label_utama'][p] for u in ('sitasi_langsung','rujukan_bersama')]
    ok=all(x['OE']<1 and x['p_holm']<.05 and x['bootstrap95'][1]<1 for x in c); S[p]='jurang' if ok else 'tidak berbeda meyakinkan dari harapan'
O['simpulan_aturan_terkunci']=S
d=O['dokumen_campuran_492']; e,q,h=(d['sitasi'][k] for k in ('X_EQ-E','X_EQ-Q','dok_penghubung_X_EQ'))
sisi=[x['teramati']/x['harapan']>=x['nol95'][0] for x in (e,q)]
O['simpulan_dokumen_campuran']='condong ke satu sisi' if not all(sisi) else 'penghubung' if h['OE']>1 and h['p_holm']<.05 else 'bertaut dengan kedua sisi sebanyak yang diharapkan'
L=pd.read_csv('label_final/final.csv').set_index('id'); P=pd.read_csv('../02_korpus/korpus_kanonis_610_20261213.csv').set_index('id'); L['asal']=P.asal_korpus
def w(k,n): z=1.96;p=k/n;c=(p+z*z/2/n)/(1+z*z/n);h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/(1+z*z/n);return dict(k=int(k),n=int(n),persen=round(100*p,1),wilson95=[round(100*(c-h),1),round(100*(c+h),1)])
T={}
for nm,X in (('492',L[L.asal=='utama']),('610',L)):
    y=lambda c:X[c]=='ya'
    T[nm]={f'{b} di antara {a}=ya':w((y(a)&y(b)).sum(),y(a).sum()) for a,b in (('energi','mutu'),('energi','mutu_bioaktif'),('mutu','energi'),('kinetika','mutu'),('kinetika','energi'),('mutu','kinetika'))}
    T[nm]['mutu di antara energi=tidak']=w((~y('energi')&y('mutu')).sum(),(~y('energi')).sum()); T[nm]['campuran memuat energi dan mutu']=w(((X.label_utama=='campuran')&y('energi')&y('mutu')).sum(),(X.label_utama=='campuran').sum())
O['tumpang_tindih_isi']=T; json.dump(O,open('hasil/model_nol_label_final.json','w'),indent=1,ensure_ascii=False)
print(S,O['simpulan_dokumen_campuran']); [print(n,k,v) for n in T for k,v in T[n].items()]
