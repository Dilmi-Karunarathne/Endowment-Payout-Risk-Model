"""Integration and accounting checks for the updated 17-index investment data forward model."""
from dataclasses import replace
import numpy as np
import pytest
from forward_model import (Options, STRATEGIES, BENCHMARK, ASSETS, group,
                              load, run, sampled_market, historical_summary, institutional)


def test_portfolio_handoff_integrity():
    data=load()
    assert len(ASSETS)==17
    assert data['quarters'][0]=='2007Q1'
    assert set(data['weights'])==set(STRATEGIES['Small']+STRATEGIES['Large']+(BENCHMARK,))
    for k,v in data['weights'].items():
        assert np.isclose(v['current'].sum(),1)
        assert np.all(v['current']>=0)
    assert 8 < data['historical_cagr'][BENCHMARK]*100 < 9


def test_size_group_and_options():
    assert group(500)=='Small' and group(500.01)=='Large'
    with pytest.raises(ValueError): run(Options(initial_m=3000,strategy='Small_StaticPolicy'))
    with pytest.raises(ValueError): run(Options(paths=200))


def test_baseline_is_deterministic_and_accounting_reconciles():
    opts=Options()
    a=run(opts); b=run(opts)
    assert a['metrics']==b['metrics']
    df=a['annual_detail']
    assert len(df)==5000 and len(df.path_id.unique())==1000
    assert df.accounting_residual.abs().max() < 1e-7
    assert np.allclose(df.ending_assets,df.ending_eligible_assets+df.ending_restricted_assets)
    assert (df.actual_payout <= df.planned_payout+1e-7).all()
    assert (df.unpaid_payout>=-1e-9).all()
    assert (df.ending_cash>=-1e-9).all()
    assert np.allclose(df.planned_payout-df.actual_payout,df.unpaid_payout)
    assert np.allclose(df.ending_assets,df.beginning_assets+df.investment_gain_net_of_rebalancing+df.new_restricted_gifts-df.actual_payout-df.extra_support_paid-df.asset_sale_cost)


def test_market_draws_match_across_strategies():
    draws_a=sampled_market(1000,42,'Baseline')
    draws_b=sampled_market(1000,42,'Baseline')
    for a,b in zip(draws_a,draws_b): assert np.array_equal(a,b)


def test_both_sizes_and_all_strategies():
    for sz in (150.,3000.):
        for strat in STRATEGIES[group(sz)]+(BENCHMARK,):
            v=run(Options(initial_m=sz,strategy=strat))
            assert v['metrics']['max_accounting_residual_m'] < 1e-6
            assert np.isfinite(v['metrics']['median_ending_real_m'])
            assert v['annual_detail'].ending_assets.min()>=0


def test_enrollment_support_is_not_automatically_paid():
    o=Options()
    base=run(o)
    stress=run(replace(o,scenario='10% enrollment decline'))
    policy=run(replace(o,scenario='10% enrollment decline',policy='Request extra enrollment support'))
    assert np.allclose(base['yearly'].mean_actual_payout_m,stress['yearly'].mean_actual_payout_m)
    assert stress['yearly'].mean_enrollment_gap_m.iloc[0] > 0
    assert stress['yearly'].mean_enrollment_gap_m.iloc[1] > 0
    assert stress['yearly'].mean_enrollment_gap_m.iloc[-1] == 0
    assert stress['yearly'].mean_support_gap_m.iloc[1] > base['yearly'].mean_support_gap_m.iloc[1]
    assert stress['annual_detail'].extra_support_paid.sum()==0
    assert policy['annual_detail'].extra_support_paid.sum()>0
    assert policy['metrics']['median_ending_real_m'] < stress['metrics']['median_ending_real_m']
    assert policy['metrics']['max_accounting_residual_m']<1e-7


def test_raw_percentiles_and_composite_profiles():
    low=institutional(Options(profile='Low'))
    high=institutional(Options(profile='High'))
    favorable=institutional(Options(profile_mode='Favorable / Base / Unfavorable',profile='Low'))
    unfavorable=institutional(Options(profile_mode='Favorable / Base / Unfavorable',profile='High'))
    assert favorable['expenses_to_endowment_ratio']==low['expenses_to_endowment_ratio']
    assert favorable['gift_rate']==high['gift_rate']
    assert unfavorable['expenses_to_endowment_ratio']==high['expenses_to_endowment_ratio']
    assert unfavorable['gift_rate']==low['gift_rate']


def test_stress_and_policy_cashflows():
    o=Options()
    for st in ('High inflation & rates','Prolonged downturn & liquidity pressure','10% enrollment decline'):
        v=run(replace(o,scenario=st,policy='4% spending rate'))
        assert v['metrics']['max_accounting_residual_m']<1e-6
        assert np.isfinite(v['annual_detail'].real_endowment).all()


def test_historical_cagr_is_from_supplied_portfolio_net_return_series():
    h=historical_summary()
    assert len(h)==7
    val=h.loc[h.ID=='Small_OptimizedAnnual','Historical annualized net return (%)'].iloc[0]
    assert np.isclose(val,11.11,atol=.02)
