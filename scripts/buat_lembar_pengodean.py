"""Lembar kosong per pengode dari tabel buku kode, dan teks per halaman. Jalankan ulang setelah buku kode final."""
import re,csv,os,sys,glob,pymupdf
R='../04_pengodean/'; s=open(R+'buku_kode_rq3.md').read(); INTI='B5 B8 B11 C1 C5 D2 E1 E8 F1 K P2'.split()
kode=[(a,b,c) for a,b,c in re.findall(r'^\| ([A-FP]\d+) \| (.+?) \| (.+?) \|$',s,re.M)]
i=[k[0] for k in kode].index('P1'); kode.insert(i,('K','Energi dan senyawa penanda pada percobaan yang sama','K0 / K1 / K2 / K3 / K4'))
assert all(x in [k[0] for k in kode] for x in INTI) and len(kode)==len({k[0] for k in kode})
T={r['id']:r['Title'] for r in csv.DictReader(open('../02_korpus/korpus_kanonis_610_20261213.csv'))}
inti=[r['id'] for r in csv.DictReader(open('studi_inti_25_plus_5.csv')) if r['status']=='inti']; pilot=['M401','M130','M362','S233','S295']
G=[('G1_energi_spesifik',),('G2_energi_lain',),('G3_senyawa_tunggal',),('G4_golongan_aktivitas',),('G5_lot_sama',)]
for p in ('pengode1','pengode2'):
    for nama,ids in (('pilot',pilot),('utama',inti)):
        f1,f2=(f'{R}{p}/{nama}_lembar{n}.csv' for n in (1,2))
        for f in (f1,f2):
            if os.path.exists(f) and any((r.get('nilai') or r.get('kondisi')) for r in csv.DictReader(open(f))): sys.exit('sudah terisi: '+f)
        w=csv.writer(open(f1,'w',newline='')); w.writerow('id judul kode isi pilihan nilai rincian halaman kutipan catatan'.split())
        for x in ids: [w.writerow([x,T[x],k,b,c,'','','','','']) for k,b,c in kode]
        h=['id','no_kondisi','kondisi']; [h.extend([g[0],g[0][:2]+'_nilai',g[0][:2]+'_halaman',g[0][:2]+'_kutipan']) for g in G]
        w=csv.writer(open(f2,'w',newline='')); w.writerow(h+['catatan']); [w.writerow([x]+['']*(len(h))) for x in ids]
os.makedirs(R+'teks',exist_ok=True)
for f in glob.glob('pdf/*.pdf'):
    d=pymupdf.open(f); open(R+'teks/'+os.path.basename(f)[:-4]+'.txt','w').write('\n'.join(f'=== halaman {n+1} ===\n{q.get_text()}' for n,q in enumerate(d)))
print(len(kode),'kode:',' '.join(k[0] for k in kode)); print(len(pilot),'pilot;',len(inti),'inti')
