"""Reproducible precomputation for 5,000-path baseline and selected stresses.
Outputs are illustrative and REQUIRE investment/institutional sign-off before presentation as final.
Run: python precompute_final_results.py
"""
from dataclasses import replace, asdict
from pathlib import Path
import json
import pandas as pd
from forward_model import Options, STRATEGIES, BENCHMARK, run, NAMES, cohort_for_size

OUT=Path(__file__).parent/'data'/'precomputed_5000'
OUT.mkdir(parents=True,exist_ok=True)
rows=[]; annual=[]
for group,amount in (('Small',150.),('Large',3000.)):
    for strategy in STRATEGIES[group]+(BENCHMARK,):
        for scenario,policy in [
            ('Baseline','Keep spending rule'),
            ('High inflation & rates','Keep spending rule'),
            ('Prolonged downturn & liquidity pressure','Keep spending rule'),
            ('10% enrollment decline','Keep spending rule'),
            ('10% enrollment decline','Request extra enrollment support'),
        ]:
            o=Options(initial_m=amount,strategy=strategy,paths=5000,scenario=scenario,policy=policy)
            result=run(o)
            labels={'Size':group,'Starting endowment ($M)':amount,'Strategy_ID':strategy,
                    'Strategy':NAMES[strategy],'Institutional cohort':cohort_for_size(amount), 'Scenario':scenario,'Policy':policy}
            rows.append({**labels,**result['metrics']})
            y=result['yearly'].copy()
            for k,v in labels.items(): y[k]=v
            annual.append(y)
summary=pd.DataFrame(rows)
summary.to_csv(OUT/'summary_all_strategies.csv',index=False)
annual=pd.concat(annual,ignore_index=True)
annual.to_csv(OUT/'yearly_all_strategies.csv',index=False)
(OUT/'metadata.json').write_text(json.dumps({
    'engine':'the model 17-asset forward prototype v5','seed':42,'paths':5000,
    'scenarios':['Baseline','High inflation & rates','Prolonged downturn & liquidity pressure','10% enrollment decline'],
    'initial_endowment_m':[150,3000],
    'institution':'Private','profile':'Base (raw median P50)',
    'source':'November 2026 portfolio data and exact FY2020–FY2024 $101M–$250M/$1B–$5B institutional cohort data',
    'institutional_cohorts': {'150M':'101M-250M','3000M':'1B-5B'},
    'limitations':'Forward weights from Aug 2026 frozen for Optimized Annual. Sampled asset joint returns 2007Q1–2026Q2. Enrollment assumptions provisional and not validated. Not a full monthly portfolio optimizer.',
},indent=2))
print('Saved',len(summary),'case summaries and',len(annual),'annual case rows to',OUT)
