"""Reproducible internal validation of the 2026 endowment research model.

Run: python final_validation.py
This script does not change the simulation method or user interface.
"""
from dataclasses import replace
from pathlib import Path
import json, math
import numpy as np
import pandas as pd
from forward_model import (Options, run, STRATEGIES, BENCHMARK, NAMES,
                           ASSETS, load, institutional, cohort_for_size)
from analysis_helpers import (peer_comparison, historical_risk, return_validation_table,
                              portfolio_exposures)

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'data'/'final_validation_1000'
OUT.mkdir(parents=True,exist_ok=True)
SEEDS=(42,7,101,2026,31415)
CORE=[(150.,sid) for sid in STRATEGIES['Small']+(BENCHMARK,)]+[(3000.,sid) for sid in STRATEGIES['Large']+(BENCHMARK,)]

def opt(amount,sid,inst='Private',seed=42,paths=1000,**k):
    return Options(initial_m=amount,strategy=sid,institution=inst,profile='Base',paths=paths,seed=seed,**k)

def sanity(r):
    a=r['annual_detail'];m=r['metrics'];o=r['options']
    assert len(a)==o.paths*5 and a.path_id.nunique()==o.paths
    assert np.isfinite(a.select_dtypes(include='number').to_numpy()).all(), 'NaN or infinite model output'
    for col in ['planned_payout','actual_payout','unpaid_payout','capital_calls_due','capital_calls_paid','extra_support_paid','ending_assets','ending_eligible_assets','ending_restricted_assets','asset_sale_cost']:
        assert float(a[col].min())>=-1e-7,(col,a[col].min())
    assert (a.actual_payout<=a.planned_payout+1e-8).all()
    assert (a.extra_support_paid<=a.extra_support_requested+1e-8).all()
    assert (a.capital_calls_paid<=a.capital_calls_due+1e-8).all()
    assert (a.unpaid_payout-a.planned_payout+a.actual_payout).abs().max()<1e-7
    assert (a.ending_eligible_assets+a.ending_restricted_assets-a.ending_assets).abs().max()<1e-7
    assert abs(m['max_accounting_residual_m'])<1e-6
    assert (a.extra_support_needed-a.tuition_revenue_lost.add(-a.operating_expense_growth_avoided).clip(lower=0)).abs().max()<1e-8
    if o.scenario=='Baseline':
        assert float(a.extra_support_paid.max())==0 and float(a.extra_support_needed.max())==0
    if o.policy=='Request extra enrollment support':
        assert (a.planned_payout+a.extra_support_requested<=.05*a.beginning_assets+1e-7).all()
    if o.spending_method=='Three-year average':
        assert (a.planned_payout>=.03*a.beginning_assets-1e-8).all()
        assert (a.planned_payout<=.05*a.beginning_assets+1e-8).all()
    # Recheck every path/year, including both costs and restricted gifts.
    assert (a.ending_assets-a.beginning_assets-a.investment_gain_net_of_rebalancing-a.new_restricted_gifts +a.actual_payout+a.extra_support_paid+a.asset_sale_cost).abs().max()<1e-6
    return True

summary=[];seed_rows=[];yearly_rows=[];stress_rows=[];historical_rows=[];comparison_rows=[]

# 1: Source consistency: the two different institutional cohorts really differ.
for institution in ['Private','Public']:
    for amount,cohort in [(150.,'101M-250M'),(3000.,'1B-5B')]:
        o=opt(amount,STRATEGIES['Small' if amount==150 else 'Large'][0],institution)
        assert cohort_for_size(amount)==cohort
        i=institutional(o)
        assert all(np.isfinite(float(i[x])) for x in ['effective_spending_rate','expenses_to_endowment_ratio','support_ratio','tuition_share','gift_rate'])
        if institution=='Private' and amount==150:
            assert abs(float(i['effective_spending_rate'])-.04897)<.0001
        if institution=='Private' and amount==3000:
            assert abs(float(i['effective_spending_rate'])-.0452)<.0001

# 2: Baselines across all sizes, institution types and strategies, with independent
#    recomputation of annual investment-return volatility from path-year records.
for institution in ('Private','Public'):
    for amount,sid in CORE:
        r=run(opt(amount,sid,institution)); sanity(r)
        a=r['annual_detail'];m=r['metrics']; size='Small' if amount==150 else 'Large'
        returns=(a.investment_gain_net_of_rebalancing/a.beginning_assets).to_numpy(float)
        vols=100*np.std(returns,ddof=1)
        c={'Institution':institution,'Starting endowment ($M)':amount,'Cohort':cohort_for_size(amount),
           'Strategy':NAMES[sid], 'Strategy ID':sid,'Paths':1000,'Seed':42,
           'Sim median investment CAGR (%)':m['median_investment_cagr_pct'],
           'Sim annual return volatility (%; pooled)':vols,
           'Historical strategy CAGR 15y (%)':m['historical_cagr_pct'],
           'Return gap from historical (pp)':m['median_investment_cagr_pct']-m['historical_cagr_pct'],
           'Historical peer 5y median (%)':float(peer_comparison(size,5).query('Strategy_ID == @sid')['Peer median'].iloc[0])*100,
           'Median ending real wealth / initial (%)':100*m['median_ending_real_m']/amount,
           'Unpaid payout probability (%)':m['unpaid_payout_probability_pct'],
           'Median minimum liquidity buffer (x)':m['median_min_liquidity_buffer_x'],
           'Prob. real eligible erosion (%)':m['eligible_erosion_probability_pct'],
           'ES95 purchasing-power shortfall (%)':m['purchasing_power_es95_pct'],
           'Support gap probability (%)':m['support_gap_probability_pct'],
           'Max annual asset reconciliation error ($M)':m['max_accounting_residual_m']}
        summary.append(c)
        if institution=='Private' and (sid.endswith('StaticPolicy') or sid.endswith('OptimizedAnnual')):
            for _,year in r['yearly'].iterrows():
                t=year.to_dict();t.update({'Institution':institution,'Initial endowment ($M)':amount,'Strategy':NAMES[sid]});yearly_rows.append(t)

# 3: Stability over five seeds, using identical seed for strategy and size comparisons.
for amount,sid in CORE:
    for seed in SEEDS:
        r=run(opt(amount,sid,'Private',seed=seed)); sanity(r)
        m=r['metrics'];seed_rows.append({'Institution':'Private','Initial endowment ($M)':amount,'Strategy':NAMES[sid],
            'Strategy ID':sid,'Paths':1000,'Seed':seed,
            'Median investment CAGR (%)':m['median_investment_cagr_pct'],
            'Real ending wealth / initial (%)':100*m['median_ending_real_m']/amount,
            'Unpaid payout probability (%)':m['unpaid_payout_probability_pct'],
            'Median min liquidity buffer (x)':m['median_min_liquidity_buffer_x'],
            'ES95 (%)':m['purchasing_power_es95_pct'],
            'Principal erosion prob (%)':m['eligible_erosion_probability_pct']})

# 4: Sensitivity to 5,000 paths for a four-case representative sample.
for amount in [150.,3000.]:
    for sid in (STRATEGIES['Small' if amount==150 else 'Large'][0],STRATEGIES['Small' if amount==150 else 'Large'][-1]):
        r1000=run(opt(amount,sid,'Private',seed=42,paths=1000));r5000=run(opt(amount,sid,'Private',seed=42,paths=5000));sanity(r5000)
        comparison_rows.append({'Initial endowment ($M)':amount,'Strategy':NAMES[sid],
            '1000 median CAGR (%)':r1000['metrics']['median_investment_cagr_pct'],
            '5000 median CAGR (%)':r5000['metrics']['median_investment_cagr_pct'],
            'Return difference (pp)':r1000['metrics']['median_investment_cagr_pct']-r5000['metrics']['median_investment_cagr_pct'],
            '1000 ES95 (%)':r1000['metrics']['purchasing_power_es95_pct'],
            '5000 ES95 (%)':r5000['metrics']['purchasing_power_es95_pct'],
            '1000 unpaid risk (%)':r1000['metrics']['unpaid_payout_probability_pct'],
            '5000 unpaid risk (%)':r5000['metrics']['unpaid_payout_probability_pct']})

# 5: Verify enrollment stress is budgeting-only until the additional-support response.
for institution in ('Private','Public'):
    for amount in (150.,3000.):
        sid=STRATEGIES['Small' if amount==150 else 'Large'][0]
        base=run(opt(amount,sid,institution));sanity(base)
        enrollment=run(opt(amount,sid,institution,scenario='10% enrollment decline'));sanity(enrollment)
        assert np.allclose(base['annual_detail'].actual_payout,enrollment['annual_detail'].actual_payout)
        assert np.allclose(base['annual_detail'].planned_payout,enrollment['annual_detail'].planned_payout)
        for scenario,policy in [
                ('10% enrollment decline','Keep spending rule'),
                ('10% enrollment decline','Request extra enrollment support'),
                ('10% enrollment decline','Five-year average spending'),
                ('High inflation & rates','Keep spending rule'),
                ('Prolonged downturn & liquidity pressure','Keep spending rule')]:
            kwargs=dict(scenario=scenario,policy=policy)
            if policy=='Five-year average spending':kwargs['spending_method']='Five-year average'
            r=run(opt(amount,sid,institution,**kwargs));sanity(r)
            m=r['metrics']; a=r['annual_detail'];
            stress_rows.append({'Institution':institution,'Initial endowment ($M)':amount,
                 'Scenario':scenario,'Policy':policy,
                 'Median ending real wealth / initial (%)':100*m['median_ending_real_m']/amount,
                 'Unpaid payout risk (%)':m['unpaid_payout_probability_pct'],
                 'Median minimum liquidity buffer (x)':m['median_min_liquidity_buffer_x'],
                 'Mean 2027 enrollment gap ($M)':float(a.loc[a.year==2027,'extra_support_needed'].mean()),
                 'Mean 2028 enrollment gap ($M)':float(a.loc[a.year==2028,'extra_support_needed'].mean()),
                 'Mean cumulative extra support actually paid ($M)':float(a.groupby('path_id').extra_support_paid.sum().mean()),
                 'ES95 (%)':m['purchasing_power_es95_pct']})

# 6: Historical benchmark comparability. Match strategy's same FIVE-YEAR period
#    to the peer ending Jun 2025 (do NOT compare with 15-year return as same period).
raw=pd.read_csv(ROOT/'data'/'portfolio_inputs_2026_11'/'strategy_monthly_returns_long.csv')
for amount,sid in CORE:
    size='Small' if amount==150 else 'Large'
    x=raw.loc[(raw.Strategy_ID==sid)&(raw.Month>='2020-07')&(raw.Month<='2025-06')].sort_values('Month')
    assert len(x)==60,(sid,len(x))
    val=100*(np.prod(1+x.Net_Return.to_numpy(float))**(12/len(x))-1)
    ph=peer_comparison(size,5)
    ref=ph.loc[ph.Strategy_ID==sid].iloc[0]
    assert abs(val-float(ref['Strategy return'])*100)<.03,(sid,val,ref['Strategy return'])
    historical_rows.append({'Size':size,'Strategy':NAMES[sid], 'Strategy ID':sid,
        'Strategy historical return Jul2020–Jun2025 (%)':val,
        'Institutional peer P25 (%)':100*float(ref['Peer P25']),
        'Institutional peer median (%)':100*float(ref['Peer median']),
        'Institutional peer P75 (%)':100*float(ref['Peer P75']),
        'Institutions':int(ref['Institution count']),
        'Within historical institutional interquartile band':bool(100*ref['Peer P25']<=val<=100*ref['Peer P75'])})

for name,rs in [('baseline_1000.csv',summary),('seed_stability_1000.csv',seed_rows),
  ('reference_1000_vs_5000.csv',comparison_rows),('stress_policies_1000.csv',stress_rows),
  ('matched_historical_peers.csv',historical_rows),('annual_cashflow_core_1000.csv',yearly_rows)]:
    pd.DataFrame(rs).to_csv(OUT/name,index=False)

# 7: Seed spread diagnostics; paired data are read from CSV for auditability.
stability=pd.DataFrame(seed_rows)
spread=stability.groupby(['Initial endowment ($M)','Strategy'],as_index=False).agg(
  median_CAGR_pct=('Median investment CAGR (%)','median'),
  min_CAGR_pct=('Median investment CAGR (%)','min'),
  max_CAGR_pct=('Median investment CAGR (%)','max'),
  min_ES95_pct=('ES95 (%)','min'),max_ES95_pct=('ES95 (%)','max'),
  min_payout_risk_pct=('Unpaid payout probability (%)','min'),
  max_payout_risk_pct=('Unpaid payout probability (%)','max'),
  min_wealth_pct=('Real ending wealth / initial (%)','min'),
  max_wealth_pct=('Real ending wealth / initial (%)','max'))
spread['CAGR seed spread (pp)']=spread.max_CAGR_pct-spread.min_CAGR_pct
spread['ES95 seed spread (pp)']=spread.max_ES95_pct-spread.min_ES95_pct
spread.to_csv(OUT/'seed_spread_summary.csv',index=False)
metadata={
 'model_version':'Research Updates Nov 29 2026 / independent validation Nov 30 2026',
 'methods':'5-year forward Monte Carlo, 4-quarter block bootstrap, 17 assets, 2007Q1–2026Q2 history',
 'seeds':SEEDS,'default_paths':1000,'main_research_sizes_usd_millions':[150,3000],
 'source_caveats':['Annual optimizer is not implemented in forward simulation',
                   'Public 1-year enrollment stress timing interpretation is unconfirmed',
                   'No independent future 2027–2031 return target exists',
                   'Portfolio-return comparisons use different historical and forward windows',
                   'Peer risk distributions unavailable in provided peer benchmark CSV'],
 'cashflow_identity':'ending = beginning + gains net of routine rebalancing + restricted gifts - actual payout - extra funded support - asset-sale costs',
 'zero_event_upper_bound_95pct_in_1000_paths':100*(1-math.pow(.05,1/1000)),
 'status':'Validation evidence; not faculty investment research signoff',
}
(OUT/'metadata.json').write_text(json.dumps(metadata,indent=2))
print('CORE RETURNS PRIVATE STATIC:')
print(pd.DataFrame(summary).query('Institution=="Private"').to_string(index=False,columns=['Starting endowment ($M)','Strategy','Sim median investment CAGR (%)','Historical strategy CAGR 15y (%)','Unpaid payout probability (%)','ES95 purchasing-power shortfall (%)']))
print('\nSTABILITY:')
print(spread[['Initial endowment ($M)','Strategy','CAGR seed spread (pp)','ES95 seed spread (pp)','min_payout_risk_pct','max_payout_risk_pct']].round(2).to_string(index=False))
print('\n1K VS 5K:')
print(pd.DataFrame(comparison_rows).round(2).to_string(index=False))
print('\nHISTORICAL PEER COMPARISON:')
print(pd.DataFrame(historical_rows).round(2).to_string(index=False))
print('\nSTRESS:')
print(pd.DataFrame(stress_rows).query('Policy=="Keep spending rule" or Policy=="Request extra enrollment support"').round(2).to_string(index=False))
print('\nValidated',len(summary),'baseline 1000-path scenarios,',len(seed_rows),'seed cases,',len(stress_rows),'stress/policy cases,',len(comparison_rows),'5000-path checks.')
