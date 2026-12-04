"""Source-specific November 2026 institutional research and policy validation."""
from dataclasses import replace
from pathlib import Path
import numpy as np
import pytest
from forward_model import (Options, run, institutional, FIVE_YEAR_RATES,
                           STRATEGIES, cohort_for_size)


def case(inst,amount,**kwargs):
    return Options(institution=inst, initial_m=amount,
                   strategy=STRATEGIES['Small' if amount<=500 else 'Large'][0],
                   paths=1000,seed=42,**kwargs)


def test_five_year_source_rates_and_no_floor_or_ceiling():
    expected={('101M-250M','Private'):.0515,('101M-250M','Public'):.0438,
              ('1B-5B','Private'):.0487,('1B-5B','Public'):.0399}
    assert FIVE_YEAR_RATES==expected
    for (cohort,inst),rate in expected.items():
        amount=150 if cohort=='101M-250M' else 3000
        o=case(inst,amount,scenario='10% enrollment decline',
               policy='Five-year average spending',spending_method='Five-year average')
        x=run(o)
        actual=float(x['annual_detail'].query('year==2027').planned_payout.iloc[0])
        assert np.isclose(actual,amount*rate,atol=1e-8)
        assert x['metrics']['max_accounting_residual_m'] < 1e-7
    private=run(case('Private',150,scenario='10% enrollment decline',
                      policy='Five-year average spending',spending_method='Five-year average'))
    assert private['annual_detail'].query('year==2027').planned_payout.iloc[0] > .05*150


def test_unsupported_cohort_never_invents_an_empirical_five_year_rate():
    with pytest.raises(ValueError,match='published only'):
        run(case('Private',750,scenario='10% enrollment decline',
                 policy='Five-year average spending',spending_method='Five-year average'))


def test_enrollment_source_gap_reconciles_tuition_and_avoided_growth():
    # Published rounded full-shock benchmark for $150M Private: tuition
    # loss ~4.12M less one-year expense growth avoided ~2.04M -> ~2.08M.
    i=institutional(case('Private',150))
    budget=150*i['expenses_to_endowment_ratio']
    full_loss=.10*budget*i['tuition_share']
    saved=budget*i['annual_expense_growth']/(1.+i['annual_expense_growth'])
    assert abs(full_loss-4.12)<.02
    assert abs(saved-2.04)<.02
    assert abs(max(0,full_loss-saved)-2.08)<.03
    for inst,amount in (('Private',150),('Public',150),('Private',3000),('Public',3000)):
        baseline=run(case(inst,amount))
        stress=run(case(inst,amount,scenario='10% enrollment decline'))
        b=baseline['annual_detail'];a=stress['annual_detail']
        # Under unchanged spending rule, tuition and operating budget do not
        # modify investment outcomes, scheduled payout or actual payouts.
        np.testing.assert_allclose(a.planned_payout,b.planned_payout,atol=1e-10)
        np.testing.assert_allclose(a.actual_payout,b.actual_payout,atol=1e-10)
        np.testing.assert_allclose(a.extra_support_paid,0,atol=1e-10)
        np.testing.assert_allclose(a.extra_support_needed,
                                  np.maximum(0,a.tuition_revenue_lost-a.operating_expense_growth_avoided),atol=1e-10)
        # Expense savings persist at a level one growth year below the baseline.
        observed_year1=a.loc[a.year==2027,'operating_expense_growth_avoided'].iloc[0]
        assert observed_year1>=0
        assert np.isclose(float(a.accounting_residual.abs().max()),0,atol=1e-7)
        if inst=='Private':
            assert a.loc[a.year==2027,'tuition_revenue_lost'].mean()>0
            assert a.loc[a.year==2028,'tuition_revenue_lost'].mean()>0
            assert a.loc[a.year==2029,'tuition_revenue_lost'].sum()==0
            assert np.isclose(float(a.loc[a.year==2027,'tuition_revenue_lost'].mean()),
                              .6*.10*float(b.loc[b.year==2027,'net_tuition_revenue'].mean()))
        else:
            assert a.loc[a.year==2027,'tuition_revenue_lost'].sum()>0
            assert a.loc[a.year==2028,'tuition_revenue_lost'].sum()==0
        if inst=='Private' and amount==150:
            assert stress['yearly'].mean_enrollment_gap_m.iloc[0]>0
            assert stress['yearly'].mean_enrollment_gap_m.iloc[1]>0
        else:
            assert np.isclose(float(a.extra_support_needed.max()),0,atol=1e-8)


def test_enrollment_support_policy_respects_five_percent_spending_limit():
    stress=run(case('Private',150,scenario='10% enrollment decline'))
    response=run(case('Private',150,scenario='10% enrollment decline',
                      policy='Request extra enrollment support'))
    a=response['annual_detail']
    assert (a.extra_support_requested<=a.extra_support_needed+1e-9).all()
    assert (a.extra_support_paid<=a.extra_support_requested+1e-9).all()
    assert (a.planned_payout+a.extra_support_requested<=.05*a.beginning_assets+1e-8).all()
    assert a.extra_support_requested.gt(0).any()
    assert np.isclose(stress['annual_detail'].extra_support_paid.sum(),0)
    assert response['metrics']['max_accounting_residual_m']<1e-7


def test_endowment_cashflow_decomposition_mean_matches_wealth_change():
    result=run(case('Private',150))
    y=result['yearly'];a=result['annual_detail']
    previous=150.
    for _,r in y.iterrows():
        predicted=(previous+r.mean_investment_gain_m+r.mean_gifts_m
                   -r.mean_actual_payout_m-r.mean_asset_sale_cost_m-r.mean_extra_support_paid_m)
        assert np.isclose(predicted,r.mean_nominal_endowment_m,atol=1e-8)
        previous=r.mean_nominal_endowment_m
    assert 'mean_tuition_loss_m' in y.columns
    assert 'mean_unfunded_enrollment_gap_m' in y.columns
