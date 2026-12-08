"""Run with Power BI Desktop CLOSED; configure all delivered models for this folder.
python configure_DataRoot.py             # use the folder containing this script
python configure_DataRoot.py --reset     # restore portable, blank parameter
"""
from pathlib import Path
import argparse, re
p=argparse.ArgumentParser();p.add_argument('--reset',action='store_true');args=p.parse_args()
root=Path(__file__).resolve().parent
value='' if args.reset else root.as_posix()
literal='"'+value.replace('"','""')+'"'
for project in sorted(root.glob('0[123]_*')):
    file=project/'Model.SemanticModel/definition/expressions.tmdl'
    if not file.exists():continue
    text=file.read_text(encoding='utf-8')
    text,count=re.subn(r'^expression DataRoot = .*? meta ',lambda m:'expression DataRoot = '+literal+' meta ',text,count=1,flags=re.M)
    if count!=1:raise RuntimeError('DataRoot definition not found in '+str(file))
    file.write_text(text,encoding='utf-8')
    (project/'queries/DataRoot.m').write_text(literal+' meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n',encoding='utf-8')
    print(project.name+': '+('reset to blank' if args.reset else value))
