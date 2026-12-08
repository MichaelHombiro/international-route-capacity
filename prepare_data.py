"""Fetch and verify the data release, or extract a local asset with --archive PATH.
Uses only the Python standard library; preserves the model's DataRoot-relative paths.
"""
from pathlib import Path
import argparse,json,urllib.request,hashlib,tempfile,zipfile,shutil
R=Path(__file__).resolve().parent
m=json.loads((R/'data_release.json').read_text())
p=argparse.ArgumentParser();p.add_argument('--archive',type=Path);a=p.parse_args()
with tempfile.TemporaryDirectory() as t:
    source=a.archive
    if source is None:
        source=Path(t)/m['asset']
        url='https://github.com/'+m['repository']+'/releases/download/'+m['release_tag']+'/'+m['asset']
        request=urllib.request.Request(url,headers={'User-Agent':'Public-analytics-portfolio'})
        with urllib.request.urlopen(request,timeout=120) as response,source.open('wb') as out:shutil.copyfileobj(response,out)
    with source.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    if digest!=m['sha256']:raise SystemExit('Data archive hash mismatch; nothing extracted.')
    with zipfile.ZipFile(source) as z:
        if z.testzip() is not None:raise SystemExit('Archive integrity check failed')
        prefix=m['project_folder']+'/data/'
        members=[v for v in z.infolist() if v.filename.startswith(prefix) and not v.is_dir()]
        for v in members:
            target=(R/v.filename).resolve()
            if not target.is_relative_to(R):raise SystemExit('Unsafe archive member')
        for v in members:
            target=R/v.filename;target.parent.mkdir(parents=True,exist_ok=True)
            with z.open(v) as inp,target.open('wb') as out:shutil.copyfileobj(inp,out)
print('Data extracted and SHA-256 verified. Set DataRoot to '+str(R))
