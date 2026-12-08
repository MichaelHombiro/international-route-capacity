"""Rebuild this project's data and editable definitions from its packaged raw sources.
Close Desktop and preserve manual edits first. Static GoogleSQL files remain supplied.
"""
from pathlib import Path
import json,sys
import pandas as pd
import build_data as d
R=Path(__file__).resolve().parent
if not (R/'03_International_Route_Demand_and_Capacity'/'data/raw').exists():raise SystemExit('Run prepare_data.py first, or extract the data release into this repository.')
d.traffic()
for filename,values in [('model_schema',d.SCHEMAS),('data_summary',d.SUMMARY)]:
    (R/'shared'/f'{filename}.json').write_text(json.dumps(values,indent=2,default=lambda x:float(x)))
pd.DataFrame(d.CHECKS).to_csv(R/'shared/data_validation.csv',index=False)
if any(x['status']!='PASS' for x in d.CHECKS):raise SystemExit('Source preparation checks failed')
import build_models as m
m.create_project(3)
(R/'shared/model_schema.json').write_text(json.dumps(m.S,indent=2))
import build_reports as r
r.project3()
print('Rebuilt project 3. DataRoot is blank; configure before Desktop refresh. Desktop validation is still pending.')
