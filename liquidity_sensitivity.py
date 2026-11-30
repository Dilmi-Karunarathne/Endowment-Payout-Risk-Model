"""Optional, separate, prespecified payout liquidity-deadline sensitivity.

These are not the main stress-test default settings.
"""
from pathlib import Path
import pandas as pd
from forward_model import Options,run,STRATEGIES,NAMES
seeds=(42,7,101,2026,31415)
rows=[]
for seed in seeds:
    for sid in STRATEGIES['Large']:
        for months in (3,1):
            o=Options(initial_m=3000.,strategy=sid,seed=seed,paths=1000,
                scenario='Prolonged downturn & liquidity pressure',deadline_months=months,
                reserve_years=1.0)
            r=run(o)
            rows.append({'Institution':'Private','Initial endowment ($M)':3000.,
                  'Strategy':NAMES[sid],'Seed':seed,'Paths':1000,
                  'Asset sale deadline (months)':months,
                  'Reserve years':1.0,'Scenario':o.scenario,
                  'Probability of any unpaid scheduled payout (%)':r['metrics']['unpaid_payout_probability_pct'],
                  'Median min liquidity buffer (x)':r['metrics']['median_min_liquidity_buffer_x'],
                  'Median real ending wealth / initial (%)':100*r['metrics']['median_ending_real_m']/3000.})
out=Path(__file__).parent/'data'/'final_validation_1000'/'liquidity_deadline_sensitivity.csv'
pd.DataFrame(rows).to_csv(out,index=False)
print(pd.DataFrame(rows).groupby(['Strategy','Asset sale deadline (months)'])['Probability of any unpaid scheduled payout (%)'].agg(['min','max']).to_string())
print('Saved',out)
