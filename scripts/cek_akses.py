"""Status akses saja: metadata OpenAlex dan HEAD ke proksi. Tidak ada PDF diunduh."""
import sys,subprocess,time,os; sys.path.insert(0,'../02_korpus/skrip'); import oa_client, pandas as pd
d=pd.read_csv('studi_inti_25_plus_5.csv',index_col='id')
assert os.environ.get('ULP_USER') and os.environ.get('ULP_PASS')
cfg=f'user = "{os.environ["ULP_USER"]}:{os.environ["ULP_PASS"]}"\n'
for i,r in d.iterrows():
    try:
        w=oa_client.get('works/doi:'+r.DOI,{'select':'open_access,best_oa_location,title,publication_year'})
        oa=w['open_access']; b=w.get('best_oa_location') or {}
        d.loc[i,'oa_status']=oa['oa_status']; d.loc[i,'oa_pdf']='ya' if b.get('pdf_url') else ''; d.loc[i,'oa_tautan']=b.get('pdf_url') or oa.get('oa_url') or ''; d.loc[i,'judul_openalex']=w['title']
    except Exception as e: d.loc[i,'oa_status']='galat'
    x=subprocess.run(['curl','-sI','-m','40','-K','-','-o','/dev/null','-w','%{http_code} %header{x-reason}',f'https://labs.marewai.com/pdf/{r.DOI}'],input=cfg,capture_output=True,text=True).stdout.strip()
    d.loc[i,'proksi_13des']=x; time.sleep(1)
d.to_csv('studi_inti_25_plus_5.csv')
d['cocok']=[str(a).lower()[:35]==str(b).lower()[:35] for a,b in zip(d.Title,d.judul_openalex)]
print(d[['status','DOI','Source title','oa_status','oa_pdf','proksi_13des','cocok']].to_string(max_colwidth=45))
