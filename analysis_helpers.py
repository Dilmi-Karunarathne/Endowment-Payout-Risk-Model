"""Pure presentation/analysis helpers for the four-section dashboard.

No investment assumptions or simulation calculations are changed here.
Historical peer comparisons are restricted to date-matched historical windows.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from forward_model import ASSETS, BENCHMARK, NAMES, STRATEGIES, load, ROOT

PEER_PATH = ROOT / 'data' / 'institutional_benchmarks_2025.csv'

BUCKETS = {
    'Equities': ('global_equity','us_large_cap','us_small_cap','developed_ex_us','emerging_markets','listed_real_estate'),
    'Fixed income': ('high_yield_fixed_income','treasuries','inflation_linked_bonds','investment_grade_corporate_bonds','us_aggregate'),
    'Alternatives': ('private_equity','venture_capital','hedge_funds'),
    'Commodities & gold': ('commodities','gold'),
    'Cash': ('cash_tbill',),
}

def portfolio_exposures(size):
    """Forward starting-weight exposures, not historical average holdings."""
    d=load()
    out=[]
    for sid in STRATEGIES[size]+(BENCHMARK,):
        w=d['weights'][sid]['current']
        row={'Strategy':NAMES[sid], 'Strategy_ID':sid, 'Endowment size':size}
        for name,assetnames in BUCKETS.items():
            row[name+' (%)']=100*sum(float(w[ASSETS.index(a)]) for a in assetnames)
        row['Private equity + venture (%)']=100*(w[ASSETS.index('private_equity')]+w[ASSETS.index('venture_capital')])
        row['Qualifying liquid share (%)']=100*(w @ d['liq']['Qualifying_Weight_q'].to_numpy(float))
        prof=d['liquid_profiles']
        base=prof[(prof.Strategy_ID==sid)&(prof.Case.str.startswith('Base liquidity scenario'))]
        row['Annual capital-call proxy (%)']=100*float(base.iloc[0].Calls_Scaled_to_Private_Exposure) if len(base) else 0.
        out.append(row)
    return pd.DataFrame(out)

def historical_risk(size):
    """Strategy historic net returns and sample risk (Sep 2011–Aug 2026)."""
    df=pd.read_csv(ROOT/'data'/'portfolio_inputs_2026_11'/'strategy_monthly_returns_long.csv')
    df=df[(df.Month>='2011-09')&(df.Month<='2026-08')]
    out=[]
    for sid in STRATEGIES[size]+(BENCHMARK,):
        x=df.loc[df.Strategy_ID==sid].sort_values('Month').Net_Return.to_numpy(float)
        if len(x)==0: continue
        cum=np.cumprod(np.r_[1.,1.+x]); dd=np.min(cum/np.maximum.accumulate(cum)-1)
        out.append({'Strategy':NAMES[sid], 'Strategy_ID':sid, 'Annualized net return (%)':100*(np.prod(1+x)**(12/len(x))-1),
                    'Annualized volatility (%)':100*np.std(x,ddof=1)*np.sqrt(12),
                    'Maximum drawdown (%)':100*dd, 'Months':len(x)})
    return pd.DataFrame(out)

def peer_comparison(size,horizon=5):
    """Matched-to-peer 2025 fiscal historical returns; not forward 2027–31 forecasts."""
    d=pd.read_csv(PEER_PATH)
    peer_group='Small (levels 1-4)' if size=='Small' else 'Large (levels 5-7)'
    d=d[(d['Peer group']==peer_group)&(d['Horizon years']==int(horizon))]
    return d.copy().reset_index(drop=True)

def return_validation_table(named_results, horizon=5):
    """Direct, explicitly non-equivalent comparison of simulated investment returns,
    historical strategy results, and observed endowment peer performance.

    No separate portfolio-return target exists in institutional_profiles.csv.
    Simulated P10/P90 represent the spread across Monte Carlo outcomes, not
    statistical uncertainty in the median and not cross-institution peer bands.
    """
    rows=[]
    for label,result in named_results:
        opt=result['options']; m=result['metrics']
        size='Small' if opt.initial_m<=500 else 'Large'
        peers=peer_comparison(size,horizon)
        peer=peers.loc[peers.Strategy_ID==opt.strategy]
        if peer.empty:
            raise ValueError(f'Historical peer benchmark missing for {opt.strategy} / {size}')
        ref=peer.iloc[0]
        df=result['annual_detail']
        rates=(df.investment_gain_net_of_rebalancing/df.beginning_assets)
        matrix=df.assign(annual_return=rates).pivot(index='path_id',columns='year',values='annual_return')
        path_cagr=np.prod(1+matrix.to_numpy(float),axis=1)**(1/len(matrix.columns))-1
        q10,q90=np.quantile(path_cagr,[.10,.90])*100
        sim=float(m['median_investment_cagr_pct'])
        historic=float(m['historical_cagr_pct'])
        peer_median=100*float(ref['Peer median'])
        rows.append({
            'Strategy':label, 'Size':size,'Paths':int(opt.paths),
            'Simulated median investment CAGR 2027–31 (%)':sim,
            'Simulated P10 (%)':float(q10),'Simulated P90 (%)':float(q90),
            'Historical strategy CAGR Sep2011–Aug2026 (%)':historic,
            'Sim minus historical strategy (pp)':sim-historic,
            f'Observed peer median {horizon}y to Jun2025 (%)':peer_median,
            'Sim minus observed peer median (pp)':sim-peer_median,
            'Observed peer P25 (%)':100*float(ref['Peer P25']),
            'Observed peer P75 (%)':100*float(ref['Peer P75']),
        })
    return pd.DataFrame(rows)


def diagnostic_table(named_results):
    """Difference-driving diagnostics from actual calculated portfolio cash flows."""
    rows=[]
    for label,r in named_results:
        a=r['annual_detail']; m=r['metrics']
        rows.append({'Strategy':label,'Median real ending wealth ($M)':m['median_ending_real_m'],
            'Unpaid payout probability (%)':m['unpaid_payout_probability_pct'],
            'Median path-minimum liquidity (×)':m['median_min_liquidity_buffer_x'],
            'ES95 (%)':m['purchasing_power_es95_pct'],
            'Mean cumulative capital calls ($M)':a.groupby('path_id').capital_calls_due.sum().mean(),
            'Mean cumulative asset-sale costs ($M)':a.groupby('path_id').asset_sale_cost.sum().mean(),
            'Mean cumulative unpaid payout ($M)':a.groupby('path_id').unpaid_payout.sum().mean(),
            'Mean cumulative additional support ($M)':a.groupby('path_id').extra_support_paid.sum().mean(),
            'Mean cumulative support gap ($M)':a.groupby('path_id').institutional_support_gap.sum().mean()})
    return pd.DataFrame(rows)

def size_comparison(named_results):
    """Scale-independent output comparison for $150M and $3B endowments."""
    rows=[]
    for label,r in named_results:
        m=r['metrics']; init=r['options'].initial_m
        rows.append({'Case':label,'Starting endowment ($M)':init,
            'Median ending real wealth / initial (%)':100*m['median_ending_real_m']/init,
            'Median annualized portfolio return (%)':m['median_investment_cagr_pct'],
            'Unpaid payout risk (%)':m['unpaid_payout_probability_pct'],
            'Institutional support-gap risk (%)':m['support_gap_probability_pct'],
            'Minimum liquidity buffer (×)':m['median_min_liquidity_buffer_x'],
            'ES95 (%)':m['purchasing_power_es95_pct'],
            'Mean cumulative real payouts per $100M':m['mean_cumulative_real_payout_m']/init*100})
    return pd.DataFrame(rows)

def strategy_stress_deltas(named_results):
    """Pairs baseline and stress observations and reports differences with same market seeds."""
    cases={label:r for label,r in named_results}
    rows=[]
    for label,res in named_results:
        if not label.endswith(' · Baseline'): continue
        key=label.rsplit(' · ',1)[0]
        for label2,r in named_results:
            if not label2.startswith(key+' · ') or label2==label: continue
            b=res['metrics']; m=r['metrics']
            rows.append({'Strategy':key,'Case':label2.split(' · ',1)[1],
                'Change in unpaid payout risk (pp)':m['unpaid_payout_probability_pct']-b['unpaid_payout_probability_pct'],
                'Change in minimum liquidity (×)':m['median_min_liquidity_buffer_x']-b['median_min_liquidity_buffer_x'],
                'Change in ending real wealth / initial (pp)':100*(m['median_ending_real_m']-b['median_ending_real_m'])/r['options'].initial_m,
                'Change in ES95 (pp)':m['purchasing_power_es95_pct']-b['purchasing_power_es95_pct'],
                'Change in cumulative support gap ($M)':r['annual_detail'].groupby('path_id').institutional_support_gap.sum().mean()-res['annual_detail'].groupby('path_id').institutional_support_gap.sum().mean()})
    return pd.DataFrame(rows)

def preferred_strategy(named_results,objective='Payout reliability first'):
    """Transparent illustrative choice within one given set of strategy cases.

    Feasibility: <=1% chance of any missed planned payout and >=3x median path-minimum buffer.
    Infeasible portfolios appear after feasible ones. Not an investment recommendation.
    """
    rows=[]
    for label,r in named_results:
        m=r['metrics']; feasible=(m['unpaid_payout_probability_pct']<=1 and m['median_min_liquidity_buffer_x']>=3)
        rows.append({'Strategy':label,'Feasible payout criteria':bool(feasible),
                     'Unpaid payout risk (%)':float(m['unpaid_payout_probability_pct']),
                     'Liquidity buffer (×)':float(m['median_min_liquidity_buffer_x']),
                     'Ending real wealth / initial (%)':100*float(m['median_ending_real_m'])/r['options'].initial_m,
                     'ES95 (%)':float(m['purchasing_power_es95_pct'])})
    tab=pd.DataFrame(rows)
    if tab.empty: return tab
    if objective=='Maximum real wealth':
        tab=tab.sort_values(['Ending real wealth / initial (%)'],ascending=False,kind='stable')
    elif objective=='Lowest downside loss':
        tab=tab.sort_values(['ES95 (%)','Unpaid payout risk (%)'],ascending=True,kind='stable')
    else:
        tab=tab.sort_values(['Feasible payout criteria','Unpaid payout risk (%)','Ending real wealth / initial (%)'],ascending=[False,True,False],kind='stable')
    return tab.reset_index(drop=True)


def simulation_historical_risk_check(named_results):
    """Descriptive 1-year return-risk check, not an exact calibration test.

    Forward: sample SD of annual portfolio returns pooled over path-years.
    Backtest: monthly net strategy return SD times sqrt(12), Sep2011–Aug2026.
    Different historical windows, return construction and frequencies matter.
    """
    rows=[]
    history={s:historical_risk(s).set_index('Strategy_ID') for s in ('Small','Large')}
    for label,result in named_results:
        size='Small' if result['options'].initial_m<=500 else 'Large'
        sid=result['options'].strategy
        a=result['annual_detail']
        annual_returns=(a.investment_gain_net_of_rebalancing/a.beginning_assets).to_numpy(float)
        forward_vol=100*float(np.std(annual_returns,ddof=1))
        hist=float(history[size].loc[sid,'Annualized volatility (%)'])
        rows.append({'Strategy':label,'Simulated annual-return volatility (%)':forward_vol,
                     'Historical strategy annualized volatility (%)':hist,
                     'Difference (pp; diagnostic only)':forward_vol-hist,
                     'Simulated return sample (path-years)':len(annual_returns),
                     'Historical return sample (months)':int(history[size].loc[sid,'Months'])})
    return pd.DataFrame(rows)
