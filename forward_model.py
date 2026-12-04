"""November 2026 illustrative five-year, vectorized endowment payout engine.

The investment dataset supplies historical assets, current 17-index target weights, sale costs/timing,
size-specific strategies, and 70/30 benchmark. The model overlays cash-first payout,
restricted gifts, spending rules, and transparent cohort-based enrollment stress based on documented institutional benchmarks.
This is a NEW forward approximation, not a replication of the full historical
monthly portfolio optimizer and not the legacy 13-asset model.
All monetary figures are in USD millions, annual returns are simple nominal.
"""
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).parent
INPUT_DIR = ROOT / 'data' / 'portfolio_inputs_2026_11'
INST = ROOT / 'data' / 'institutional_profiles.csv'
# Institutional assumptions are matched to seven observed endowment cohorts.
# Boundaries are continuous at the workbook's rounded $M labels:
# 0–50, >50–100, >100–250, >250–500, >500–1000, >1000–5000, >5000.
COHORT_CUTOFFS = (
    (50., 'Under-50M'),
    (100., '51M-100M'),
    (250., '101M-250M'),
    (500., '251M-500M'),
    (1000., '501M-1B'),
    (5000., '1B-5B'),
)
COHORT_DISPLAY = {
    'Under-50M':'Under $50M', '51M-100M':'$51M–$100M',
    '101M-250M':'$101M–$250M', '251M-500M':'$251M–$500M',
    '501M-1B':'$501M–$1B', '1B-5B':'$1B–$5B',
    'Over-5B':'Over $5B',
}

def cohort_for_size(initial_m):
    try:
        amount=float(initial_m)
    except (ValueError,TypeError) as exc:
        raise ValueError('Enter a positive finite initial endowment in USD millions') from exc
    if not np.isfinite(amount) or amount <= 0:
        raise ValueError('Enter a positive finite initial endowment in USD millions')
    for high, name in COHORT_CUTOFFS:
        if amount <= high:
            return name
    return 'Over-5B'

ASSETS = ('global_equity','us_large_cap','us_small_cap','developed_ex_us','emerging_markets',
          'listed_real_estate','high_yield_fixed_income','commodities','gold','treasuries',
          'inflation_linked_bonds','investment_grade_corporate_bonds','us_aggregate',
          'cash_tbill','private_equity','venture_capital','hedge_funds')
STRATEGIES = {
 'Small': ('Small_StaticPolicy','Small_OptimizedFixed','Small_OptimizedAnnual'),
 'Large': ('Large_StaticPolicy','Large_PolicyEquityTrend','Large_OptimizedAnnual'),
}
BENCHMARK = 'Benchmark_70_30'
NAMES = {
 'Small_StaticPolicy': 'Static Policy', 'Small_OptimizedFixed': 'Optimized Fixed',
 'Small_OptimizedAnnual':'Optimized Annual', 'Large_StaticPolicy':'Static Policy',
 'Large_PolicyEquityTrend':'Policy Equity Trend', 'Large_OptimizedAnnual':'Optimized Annual',
 BENCHMARK: '70/30 Global Equity / US Bonds',
}
CASH = ASSETS.index('cash_tbill')
PE, VC, HF = (ASSETS.index(x) for x in ('private_equity','venture_capital','hedge_funds'))
PRIVATE = np.array([PE,VC,HF])
PUBLIC = np.array([i for i in range(len(ASSETS)) if i not in PRIVATE])
START_YEAR, YEARS = 2027, 5

# Institutional research: observed FY2020–FY2024 median rates for the
# FIVE-YEAR average *without* a floor or ceiling. No extrapolation to other
# cohorts; the main three-year baseline remains separately governed.
FIVE_YEAR_RATES = {
    ('101M-250M','Private'): 0.0515,
    ('101M-250M','Public'): 0.0438,
    ('1B-5B','Private'): 0.0487,
    ('1B-5B','Public'): 0.0399,
}


@dataclass(frozen=True)
class Options:
    institution: str = 'Private'
    profile: str = 'Base'
    profile_mode: str = 'Raw percentiles'  # Or Favorable / Base / Unfavorable
    initial_m: float = 150.0
    strategy: str = 'Small_StaticPolicy'
    paths: int = 1000
    seed: int = 42
    spending_method: str = 'Three-year average'  # Stress-only alternative: five-year uncollared moving average.
    spending_rate: float | None = None
    reserve_years: float = 1.0
    deadline_months: int = 3
    scenario: str = 'Baseline'
    policy: str = 'Keep spending rule'
    enrollment_decline: float = 0.10
    annual_inflation_add: float = 0.024


def group(initial_m):
    return 'Small' if initial_m <= 500 else 'Large'


def validate(o):
    if o.institution not in ('Private','Public') or o.profile not in ('Low','Base','High'):
        raise ValueError('Unknown institution or profile')
    if o.profile_mode not in ('Raw percentiles','Favorable / Base / Unfavorable'):
        raise ValueError('Unknown profile mode')
    # Validate arbitrary positive endowment size and automatically map its cohort.
    cohort_for_size(o.initial_m)
    if o.strategy not in STRATEGIES[group(o.initial_m)] + (BENCHMARK,):
        raise ValueError('Strategy does not match selected endowment size')
    if o.paths not in (1000,5000,10000):
        raise ValueError('1,000/5,000/10,000 simulations required')
    if o.spending_method not in ('Three-year average','Five-year average'):
        raise ValueError('Unknown spending method')
    if o.spending_rate is not None and not 0.03 <= o.spending_rate <= 0.05:
        raise ValueError('Spending rate must be 3%-5%')
    if o.policy not in ('Keep spending rule','4% spending rate','Five-year average spending','Request extra enrollment support'):
        raise ValueError('Unknown policy response')
    if o.scenario not in ('Baseline','High inflation & rates','Prolonged downturn & liquidity pressure','10% enrollment decline'):
        raise ValueError('Unknown stress scenario')
    if o.policy == 'Request extra enrollment support' and o.scenario != '10% enrollment decline':
        raise ValueError('Extra enrollment draw only applies to enrollment stress')
    # Policy experiments belong solely to Stress Testing; do not alter the baseline.
    if o.scenario == 'Baseline' and o.policy != 'Keep spending rule':
        raise ValueError('Management policy responses are stress-only; the baseline cannot change')
    if o.spending_method == 'Five-year average' and (o.scenario == 'Baseline' or o.policy != 'Five-year average spending'):
        raise ValueError('Five-year spending is a stress policy experiment, not a baseline input')
    if o.policy == 'Five-year average spending' and o.spending_method != 'Five-year average':
        raise ValueError('Five-year policy must specify the five-year spending method')
    if o.policy == 'Five-year average spending' and (cohort_for_size(o.initial_m),o.institution) not in FIVE_YEAR_RATES:
        raise ValueError('The five-year spending-policy rate is published only for the $101M–$250M and $1B–$5B cohorts')
    if not (0 <= o.enrollment_decline < 1 and 0 <= o.reserve_years <= 3):
        raise ValueError('Institutional scenario input outside supported ranges')
    if o.deadline_months not in (1,3,12):
        raise ValueError('Payout deadline must be 1, 3, or 12 months')


@lru_cache(maxsize=1)
def load():
    forward = pd.read_csv(INPUT_DIR/'forward_weights_by_signal.csv')
    for _,row in forward.iterrows():
        w = row[list(ASSETS)].to_numpy(float)
        if not np.isfinite(w).all() or not np.isclose(w.sum(),1,atol=1e-6) or (w<-1e-10).any():
            raise ValueError('Investment forward weights are invalid')
    weight_map = {}
    for name, g in forward.groupby('Strategy_ID',sort=False):
        states={float(r.Overlay_Scale_k):r[list(ASSETS)].to_numpy(float)
                for _,r in g.iterrows()}
        weight_map[name] = {'current':g.loc[g.Is_Current_State].iloc[0][list(ASSETS)].to_numpy(float),
                            'states':states}
    liq = pd.read_csv(INPUT_DIR/'liquidity_data_datateam.csv').set_index('asset_id').loc[list(ASSETS)]
    liquid_profile = pd.read_csv(INPUT_DIR/'liquidity_profile_by_strategy.csv')
    asset = pd.read_csv(INPUT_DIR/'asset_monthly_returns_long.csv').pivot(index='Month',columns='Asset_ID',values='Return').sort_index()
    macro = pd.read_csv(INPUT_DIR/'macro_and_signals_monthly.csv').set_index('Month')
    asset = asset.loc['1995-01':'2026-08', list(ASSETS)]
    merged = asset.join(macro[['CPI_Inflation_MoM','Trend_State_Known_At_Month_End']],how='inner')
    # Several hedge-fund/private indexes have early missing returns. Explicitly
    # restrict the asset-level forward bootstrap to COMPLETE historical quarters.
    # Never silently replace missing historical asset returns with zeros.
    pidx = pd.PeriodIndex(merged.index,freq='M').asfreq('Q')
    rows = []
    for q in pidx.unique():
        block = merged.loc[pidx==q]
        if len(block)!=3 or not np.isfinite(block[list(ASSETS)+['CPI_Inflation_MoM']].to_numpy(float)).all():
            continue
        ret=(1+block[list(ASSETS)]).prod().to_numpy(float)-1
        cpi=float(np.prod(1+block.CPI_Inflation_MoM)-1)
        # Use signal known BEFORE the sampled quarter begins (no look-ahead).
        previous_month=str(pd.Period(block.index[0],freq='M')-1)
        s=str(macro.loc[previous_month,'Trend_State_Known_At_Month_End']) if previous_month in macro.index else 'Risk-on (S = 1)'
        trend=0. if 'Risk-off' in s else .5 if 'Half' in s else 1.
        rows.append((str(q),ret,cpi,trend))
    quarters=[x[0] for x in rows]
    if len(rows) < 40: raise ValueError('Insufficient complete quarterly asset returns')
    # Exclude gaps and ensure block bootstrap never skips missing calendar quarters.
    ids=np.array([pd.Period(q,freq='Q').ordinal for q in quarters])
    starts=np.array([i for i in range(len(rows)-3) if np.all(np.diff(ids[i:i+4])==1)])
    if len(starts)<20: raise ValueError('Insufficient contiguous four-quarter blocks')
    historical = pd.read_csv(INPUT_DIR/'strategy_monthly_returns_long.csv')
    hist=historical[(historical.Month>='2011-09')&(historical.Month<='2026-08')]
    cagr=hist.groupby('Strategy_ID').Net_Return.apply(
        lambda s: float(np.prod(1+s.to_numpy())**(12/len(s))-1)).to_dict()
    return dict(weights=weight_map,liq=liq,liquid_profiles=liquid_profile,
                qreturns=np.stack([x[1] for x in rows]),
                qcpi=np.array([x[2] for x in rows]), qtrend=np.array([x[3] for x in rows]),
                quarters=np.array(quarters), starts=starts,historical_cagr=cagr)


def institutional(o):
    # Institutional assumptions are drawn from each size cohort, not scaled from the benchmark cohort.
    cohort=cohort_for_size(o.initial_m)
    profiles=pd.read_csv(INST)
    rows=profiles[(profiles.institution_type==o.institution)&
                  (profiles.cohort==cohort)].set_index('scenario')
    if set(rows.index)!= {'Low','Base','High'} or len(rows)!=3:
        raise ValueError(f'Incomplete cohort profile for {o.institution}: {cohort}')
    if o.profile_mode=='Raw percentiles':
        return rows.loc[o.profile].to_dict()
    selected='Base' if o.profile=='Base' else ('Low' if o.profile=='Low' else 'High')
    better_high={'gift_rate','net_tuition_growth','enrollment_growth','other_revenue_growth'}
    better_low={'expenses_to_endowment_ratio','annual_expense_growth',
                'tuition_discount_rate','tuition_discount_change','support_ratio'}
    values=rows.loc['Base'].to_dict()
    for col in better_high|better_low:
        if selected=='Base': continue
        favorable=(selected=='Low')
        values[col]=rows.loc['High' if (favorable==(col in better_high)) else 'Low', col]
    return values


def sampled_market(paths,seed, scenario):
    d=load(); rng=np.random.default_rng(seed)
    starts=d['starts'][rng.integers(len(d['starts']),size=(paths,YEARS))]
    idx=(starts[:,:,None]+np.arange(4)[None,None,:]).reshape(paths,YEARS*4)
    returns=d['qreturns'][idx].copy()
    cpi=d['qcpi'][idx].copy()
    trend=d['qtrend'][idx].copy()
    if scenario=='High inflation & rates':
        for j,q in enumerate(('2022Q1','2022Q2','2022Q3','2022Q4')):
            if q in d['quarters']:
                k=int(np.where(d['quarters']==q)[0][0]); returns[:,j,:]=d['qreturns'][k]; cpi[:,j]=d['qcpi'][k]
        returns=np.maximum(-.98,returns-.05/4)
        cpi=(1+cpi)*(1+.024/4)-1
    elif scenario=='Prolonged downturn & liquidity pressure':
        for j,q in enumerate(('2008Q1','2008Q2','2008Q3','2008Q4','2009Q1','2009Q2')):
            if q in d['quarters']:
                k=int(np.where(d['quarters']==q)[0][0]); returns[:,j,:]=d['qreturns'][k]; cpi[:,j]=d['qcpi'][k]
        returns[:,:12,:]=np.maximum(-.98,returns[:,:12,:]-.04/4)
        trend[:,:8]=0.
    return returns,cpi,trend


def rebalance_liquid(h, target, normal_cost, stressed=False):
    """Quarterly target for saleable sleeves; no PE/VC sales to fund rebalancing.

    Annual optimized weights remain frozen at Aug 2026 targets. Target PE/VC
    purchases capped at 2.5pp of total portfolio per quarter. Explicit costs
    are based on gross asset returns (not on historical net portfolio returns).
    """
    total=h.sum(axis=1)
    old=h.copy()
    desired=total[:,None]*target
    # Private holdings are not sellable for ordinary rebalancing.
    for i in (PE,VC,HF):
        desired[:,i]=np.maximum(h[:,i],np.minimum(desired[:,i],h[:,i]+.025*total))
    # If already illiquid-heavy, do not ask liquid sleeves to go negative.
    locked=desired[:,PRIVATE].sum(axis=1)
    max_l=np.maximum(total-locked,0.)
    frac=target[PUBLIC].sum()
    desired[:,PUBLIC]=max_l[:,None]*target[PUBLIC]/frac if frac>1e-12 else h[:,PUBLIC]
    delta=np.abs(desired-old)
    fees=delta @ normal_cost
    # Fee paid by liquid securities, never by an invented borrowing balance.
    available=desired[:,PUBLIC].sum(axis=1)
    fees=np.minimum(fees,available)
    scale=np.divide(available-fees,available,out=np.ones_like(available),where=available>0)
    desired[:,PUBLIC]*=scale[:,None]
    return np.maximum(desired,0.),fees


def execute_cash_first(h,planned,calls,extra,reserve,months,stressed,restriction,liq):
    """Per-path cash-first funding, public sales by least cost, not illiquid sales."""
    costs=liq['cost_stressed_mid' if stressed else 'cost_normal_mid'].to_numpy(float)
    time=liq['ttc_stressed_months' if stressed else 'ttc_normal_months'].to_numpy(int)
    eligible=np.array((time<=months),dtype=bool)
    eligible[CASH]=False
    if stressed:
        eligible[ASSETS.index('emerging_markets')]=False
        eligible[ASSETS.index('high_yield_fixed_income')]=False
    n=len(h); sale=np.zeros(n); fees=np.zeros(n)
    cash_before=h[:,CASH].copy()
    requested=planned+calls+extra+reserve
    needed=np.maximum(0,requested-h[:,CASH])
    for i in np.argsort(costs):
        if not eligible[i]: continue
        gross=np.minimum(h[:,i]*(1-restriction),needed/(1-costs[i]))
        h[:,i]-=gross
        net=gross*(1-costs[i]); h[:,CASH]+=net
        sale+=gross; fees+=gross-net
        needed=np.maximum(0.,needed-net)
    # Protect reserve as far as possible, then extra request, capital calls, payout.
    spendable=np.maximum(0,h[:,CASH]-reserve)
    extra_paid=np.minimum(extra,spendable);spendable-=extra_paid
    call_paid=np.minimum(calls,spendable);spendable-=call_paid
    payout_paid=np.minimum(planned,spendable)
    h[:,CASH]-=extra_paid+call_paid+payout_paid
    private=h[:,PE]+h[:,VC]
    pe_frac=np.divide(h[:,PE],private,out=np.full(n,.5),where=private>0)
    h[:,PE]+=call_paid*pe_frac
    h[:,VC]+=call_paid*(1-pe_frac)
    return payout_paid,call_paid,extra_paid,sale,fees,cash_before


def run(o:Options):
    validate(o)
    d=load();inst=institutional(o)
    weights=d['weights'][o.strategy]['current']
    rate=float(inst['effective_spending_rate'] if o.spending_rate is None else o.spending_rate)
    if o.policy=='4% spending rate': rate=.04
    if o.spending_method=='Five-year average':
        # This 5-year rule has its *own* observed effective rate; do not apply
        # the 3–5% collar, or reuse the 3-year rate or UI override.
        rate=FIVE_YEAR_RATES[(cohort_for_size(o.initial_m),o.institution)]
    else:
        rate=float(np.clip(rate,.03,.05))
    liquid_profile=d['liquid_profiles']
    case=liquid_profile[(liquid_profile.Strategy_ID==o.strategy)&
        (liquid_profile.Case.str.startswith('Base liquidity scenario'))]
    # Strategy-specific proxy = 2% capital-call assumption scaled by PE/VC exposure.
    call_rate=float(case.iloc[0]['Calls_Scaled_to_Private_Exposure']) if len(case) else 0.
    count=o.paths; total0=o.initial_m
    spend=np.repeat((weights*total0)[None,:],count,axis=0)
    restricted=np.zeros_like(spend)
    history=np.full((count,3),total0)
    history5=np.full((count,5),total0)
    cash_rates=d['liq']['cost_normal_mid'].to_numpy(float)
    qret,qcpi,qtrend=sampled_market(count,o.seed,o.scenario)
    expenses=np.full(count,total0*float(inst['expenses_to_endowment_ratio']))
    tuition=np.full(count,total0*float(inst['expenses_to_endowment_ratio'])*float(inst['tuition_share']))
    other=np.full(count,total0*float(inst['expenses_to_endowment_ratio'])*float(inst['other_revenue_share']))
    infl=np.ones(count); records=[]; roll_errors=[]
    for t in range(YEARS):
        year=START_YEAR+t
        opening=spend.sum(axis=1)+restricted.sum(axis=1)
        eligible_open=spend.sum(axis=1)
        invested_cost=np.zeros(count)
        for j in range(4):
            z=4*t+j
            w=weights
            if o.strategy=='Large_PolicyEquityTrend':
                # Portfolio depends on known signal; vectorize by signal groups.
                scale=qtrend[:,z].copy()
                if o.scenario=='Prolonged downturn & liquidity pressure' and t<2: scale[:]=0.
                for val in (0.,.5,1.):
                    ix=np.flatnonzero(scale==val)
                    if ix.size:
                        target=d['weights'][o.strategy]['states'][val]
                        spend[ix],f=rebalance_liquid(spend[ix],target,cash_rates); invested_cost[ix]+=f
                        restricted[ix],f=rebalance_liquid(restricted[ix],target,cash_rates); invested_cost[ix]+=f
            else:
                spend,f=rebalance_liquid(spend,w,cash_rates);invested_cost+=f
                restricted,f=rebalance_liquid(restricted,w,cash_rates); invested_cost+=f
            spend*=1+qret[:,z,:]
            restricted*=1+qret[:,z,:]
        after_returns=spend.sum(axis=1)+restricted.sum(axis=1)
        gains=after_returns-opening  # includes regular rebalance costs, not sales
        year_infl=np.prod(1+qcpi[:,4*t:4*t+4],axis=1)-1
        infl*=1+year_infl
        if o.spending_method=='Three-year average':
            planned=np.clip(rate*history.mean(axis=1),.03*opening,.05*opening)
        else:
            planned=rate*history5.mean(axis=1)  # No 3% floor / 5% ceiling.
        calls=opening * (call_rate*(1.5 if o.scenario=='Prolonged downturn & liquidity pressure' and t<3 else 1) if t<3 else 0.)
        is_enrollment=o.scenario=='10% enrollment decline'
        # Research-based shock: private tuition loses 60% of the full 10% shock
        # in the drop year and reaches the full 10% in year two, then recovers.
        # Public declines last one year: apply the full 10% within that year;
        # this deliberately resolves the source's one-year versus two-step
        # phase-in ambiguity and is explicitly disclosed in the model guide.
        if is_enrollment:
            fraction=(.6 if t==0 else 1.0 if t==1 else 0.0) if o.institution=='Private' else (1.0 if t==0 else 0.0)
            lost=tuition*o.enrollment_decline*fraction
            # Flat expenses in year one = no increase from year t=0 predecessor.
            # Normal growth resumes, leaving a one-year level shortfall versus Base.
            stressed_expenses=expenses/(1.+float(inst['annual_expense_growth']))
            avoided=expenses-stressed_expenses
        else:
            lost=np.zeros(count)
            avoided=np.zeros(count)
            stressed_expenses=expenses
        enrollment_gap=np.maximum(0.,lost-avoided)
        target_support=expenses*float(inst['support_ratio'])+enrollment_gap
        # Extra endowment spending is a *policy response*, never baseline.
        # Rule 1's 5% annual collar applies to scheduled + additional draws.
        # Even requested extra support may be restricted by the payout ceiling.
        headroom=np.maximum(0.,.05*opening-planned)
        extra_requested=np.minimum(enrollment_gap,headroom) if o.policy=='Request extra enrollment support' else np.zeros(count)
        stressed=(o.scenario=='Prolonged downturn & liquidity pressure' and t<2)
        reserve=o.reserve_years*planned
        paid,calls_paid,extra_paid,sales,sale_costs,cash_before=execute_cash_first(
            spend,planned,calls,extra_requested,reserve,o.deadline_months,stressed,
            .25 if stressed else 0.,d['liq'])
        gifts=opening*float(inst['gift_rate'])*(.5 if stressed else 1.)
        restricted[:,CASH]+=gifts
        ending=spend.sum(axis=1)+restricted.sum(axis=1)
        expected=after_returns+gifts-paid-extra_paid-sale_costs
        residual=ending-expected
        roll_errors.append(float(np.abs(residual).max()))
        if float(np.abs(residual).max())>max(1e-6,total0*1e-9):
            raise ArithmeticError('Annual cash flow reconciliation failed')
        eligible_end=spend.sum(axis=1)
        liquid=spend @ d['liq']['Qualifying_Weight_q'].to_numpy(float)
        buffer=np.divide(liquid,planned+calls+extra_requested,
                         out=np.full(count,np.nan),where=(planned+calls+extra_requested)>0)
        support_gap=np.maximum(0,target_support-paid-extra_paid)
        real=ending/infl
        eligible_real=eligible_end/infl
        record=dict(path_id=np.arange(count,dtype=int),year=year,beginning_assets=opening,
             beginning_eligible_assets=eligible_open,investment_gain_net_of_rebalancing=gains,
             rebalance_cost=invested_cost,new_restricted_gifts=gifts,
             planned_payout=planned,actual_payout=paid,unpaid_payout=np.maximum(0,planned-paid),
             capital_calls_due=calls,capital_calls_paid=calls_paid,
             extra_support_needed=enrollment_gap,extra_support_requested=extra_requested,extra_support_paid=extra_paid,
             unfunded_enrollment_gap=np.maximum(0.,enrollment_gap-extra_paid),
             tuition_revenue_lost=lost,operating_expense_growth_avoided=avoided,
             net_asset_sales=sales-sale_costs,asset_sale_cost=sale_costs,
             reserve_target=reserve,beginning_cash=cash_before,ending_cash=spend[:,CASH],
             ending_eligible_assets=eligible_end,ending_restricted_assets=restricted.sum(axis=1),
             ending_assets=ending,inflation=year_infl,cumulative_inflation=infl.copy(),
             real_endowment=real,real_payout_eligible_assets=eligible_real,
             post_payout_liquidity_buffer_x=buffer,
             required_support=target_support,institutional_support_gap=support_gap,
             net_tuition_revenue=tuition-lost,operating_expenses=stressed_expenses,
             accounting_residual=residual)
        records.append(pd.DataFrame(record))
        history=np.column_stack([history[:,1:],ending])
        history5=np.column_stack([history5[:,1:],ending])
        # Keep an unshocked expense baseline; do not repeatedly subtract the same
        # enrollment-related savings from future-year base expenses.
        expenses=expenses*(1+float(inst['annual_expense_growth']))
        tuition*=1+float(inst['net_tuition_growth'])
        other*=1+float(inst['other_revenue_growth'])
    annual=pd.concat(records,ignore_index=True)
    bypath=annual.groupby('path_id',sort=False)
    terminal=records[-1]['real_endowment'].to_numpy()
    losses=np.maximum(0,1-terminal/total0)
    worst=max(1,int(np.ceil(.05*count)))
    annual_wealth=np.stack([r.ending_assets.to_numpy() for r in records],axis=1)
    path_cagr=(annual_wealth[:,-1]/total0)**(1/YEARS)-1
    # Distinguish *investment return* from endowment growth after distributions/gifts.
    # Approximate portfolio annualized investment return via net investment gains /
    # opening total assets per year, then compound across years per path.
    yearly_r=np.stack([(r.investment_gain_net_of_rebalancing/r.beginning_assets).to_numpy() for r in records],axis=1)
    investment_cagr=np.prod(1+yearly_r,axis=1)**(1/YEARS)-1
    minbuf=np.nanmin(np.stack([r.post_payout_liquidity_buffer_x.to_numpy() for r in records],axis=1),axis=1)
    stats={
     'median_ending_real_m':float(np.median(terminal)),
     'mean_ending_nominal_m':float(records[-1].ending_assets.mean()),
     'median_investment_cagr_pct':float(100*np.median(investment_cagr)),
     'unpaid_payout_probability_pct':float(100*bypath.unpaid_payout.max().gt(1e-8).mean()),
     'median_min_liquidity_buffer_x':float(np.median(minbuf)),
     'eligible_erosion_probability_pct':float(100*bypath.apply(lambda v:(v.real_payout_eligible_assets<total0).any(),include_groups=False).mean()),
     'total_erosion_probability_pct':float(100*bypath.apply(lambda v:(v.real_endowment<total0).any(),include_groups=False).mean()),
     'support_gap_probability_pct':float(100*bypath.institutional_support_gap.max().gt(1e-8).mean()),
     'purchasing_power_es95_pct':float(100*np.sort(losses)[-worst:].mean()),
     'mean_cumulative_real_payout_m':float(np.mean(np.sum(np.stack([r.actual_payout.to_numpy()/r.cumulative_inflation.to_numpy() for r in records],axis=1),axis=1))),
     'max_accounting_residual_m':float(max(roll_errors)),
     'historical_cagr_pct':float(100*d['historical_cagr'][o.strategy]),
    }
    annual_summary=annual.groupby('year').agg(
        mean_planned_payout_m=('planned_payout','mean'),mean_actual_payout_m=('actual_payout','mean'),
        mean_unpaid_payout_m=('unpaid_payout','mean'),
        mean_support_gap_m=('institutional_support_gap','mean'),
        median_real_endowment_m=('real_endowment','median'),
        mean_nominal_endowment_m=('ending_assets','mean'),
        median_real_eligible_m=('real_payout_eligible_assets','median'),
        median_liquidity_buffer_x=('post_payout_liquidity_buffer_x','median'),
        mean_investment_gain_m=('investment_gain_net_of_rebalancing','mean'),
        mean_gifts_m=('new_restricted_gifts','mean'),
        mean_asset_sale_cost_m=('asset_sale_cost','mean'),
        mean_extra_support_paid_m=('extra_support_paid','mean'),
        mean_enrollment_gap_m=('extra_support_needed','mean'),
        mean_extra_support_requested_m=('extra_support_requested','mean'),
        mean_unfunded_enrollment_gap_m=('unfunded_enrollment_gap','mean'),
        mean_tuition_loss_m=('tuition_revenue_lost','mean'),
        mean_avoided_expense_growth_m=('operating_expense_growth_avoided','mean'),
    ).reset_index()
    return dict(options=o,metrics=stats,annual_detail=annual,yearly=annual_summary,
                sample_history_range=(str(d['quarters'][0]),str(d['quarters'][-1])))


def historical_summary():
    d=load()
    return pd.DataFrame([{'Strategy':NAMES[k], 'ID':k,'Endowment size':group(150 if k.startswith('Small_') else 3000) if k!=BENCHMARK else 'Both',
                          'Historical annualized net return (%)':round(100*v,2)}
                         for k,v in d['historical_cagr'].items()]).sort_values(['Endowment size','Strategy'])
