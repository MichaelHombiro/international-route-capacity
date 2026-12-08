"""Use the publisher's actual ASP.NET export form, selecting every field and month."""
from pathlib import Path
import urllib.request, urllib.parse, http.cookiejar, zipfile, hashlib, json, concurrent.futures
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime, timezone
ROOT = Path(__file__).resolve().parent
OUT = ROOT/'03_International_Route_Demand_and_Capacity'/'data'/'raw'
OUT.mkdir(parents=True, exist_ok=True)
URL='https://transtats.bts.gov/DL_SelectFields.aspx?QO_fu146_anzr=&gnoyr_VQ=FJE'

def retrieve(year):
    target=OUT/f't100_international_{year}.zip'
    manifest=target.with_suffix('.manifest.json')
    if target.exists() and manifest.exists():
        previous=json.loads(manifest.read_text())
        with target.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()==previous['sha256']:
                return previous
        raise RuntimeError('Existing source hash differs from manifest; preserve it and investigate.')
    if not target.exists():
        opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        html=opener.open(URL,timeout=60).read().decode()
        soup=BeautifulSoup(html,'html.parser')
        form={x['name']:x.get('value','') for x in soup.select('input[type=hidden]') if x.get('name','').startswith('__')}
        fields=[x['name'] for x in soup.select('input[type=checkbox]') if x.get('name','').isupper()]
        form.update({name:'on' for name in fields})
        form.update({'cboGeography':'All','cboYear':str(year),'cboPeriod':'All','btnDownload':'Download','chkAllVars':'on'})
        req=urllib.request.Request(URL,data=urllib.parse.urlencode(form).encode(),headers={'User-Agent':'Mozilla/5.0','Referer':URL})
        with opener.open(req,timeout=180) as response:
            data=response.read()
        if not data.startswith(b'PK'): raise RuntimeError('Publisher did not return a ZIP')
        target.write_bytes(data)
    with zipfile.ZipFile(target) as z:
        member=next(x for x in z.namelist() if x.endswith('.csv'))
        with z.open(member) as f: df=pd.read_csv(f)
    assert set(df.YEAR)=={year},'Export did not respect requested year'
    assert set(df.MONTH)==set(range(1,13)),'Missing months'
    meta={'year':year,'source_url':URL,'method':'POST publisher export form; all fields; geography All; period All; year '+str(year),
          'retrieved':datetime.now(timezone.utc).date().isoformat(),'file':target.name,'member':member,'rows':len(df),'bytes':target.stat().st_size,
          'sha256':hashlib.file_digest(target.open('rb'),'sha256').hexdigest(),'columns':df.columns.tolist(),
          'months':sorted(df.MONTH.unique().tolist())}
    target.with_suffix('.manifest.json').write_text(json.dumps(meta,indent=2))
    print(json.dumps(meta),flush=True)
    return meta

if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        list(ex.map(retrieve,[2023,2024,2025]))
