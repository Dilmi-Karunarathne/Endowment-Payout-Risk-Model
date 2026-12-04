"""Baseline/stress policy isolation and investment-return validation checks."""
from dataclasses import replace
import numpy as np
import pytest
from forward_model import Options, run, STRATEGIES, BENCHMARK
from analysis_helpers import return_validation_table, peer_comparison


def test_baseline_spending_is_locked_and_no_extra_support():
    base=run(Options(paths=1000))
    assert base['options'].spending_method=='Three-year average'
    assert base['annual_detail'].extra_support_paid.eq(0).all()
    assert base['annual_detail'].extra_support_requested.eq(0).all()
    with pytest.raises(ValueError,match='stress policy'):
        run(Options(spending_method='Five-year average'))
    with pytest.raises(ValueError,match='stress-only'):
        run(Options(policy='4% spending rate'))
    with pytest.raises(ValueError,match='stress-only'):
        run(Options(policy='Five-year average spending',spending_method='Five-year average'))


def test_five_year_average_only_as_explicit_stress_policy():
    unchanged=run(Options(scenario='10% enrollment decline'))
    alt=run(Options(scenario='10% enrollment decline',policy='Five-year average spending',spending_method='Five-year average'))
    assert unchanged['annual_detail'].extra_support_paid.eq(0).all()
    assert alt['annual_detail'].extra_support_paid.eq(0).all()
    assert not np.allclose(unchanged['yearly'].mean_planned_payout_m,alt['yearly'].mean_planned_payout_m)
    assert alt['metrics']['max_accounting_residual_m']<1e-6
    with pytest.raises(ValueError,match='Five-year policy'):
        run(Options(scenario='10% enrollment decline',policy='Five-year average spending'))
    with pytest.raises(ValueError,match='policy experiment'):
        run(Options(scenario='10% enrollment decline',spending_method='Five-year average'))


def test_extra_enrollment_support_is_a_separate_stress_response():
    alt=run(Options(scenario='10% enrollment decline',policy='Five-year average spending',spending_method='Five-year average'))
    support=run(Options(scenario='10% enrollment decline',policy='Request extra enrollment support'))
    assert alt['annual_detail'].extra_support_requested.sum()==0
    assert support['annual_detail'].extra_support_requested.sum()>0
    assert support['annual_detail'].extra_support_paid.sum()>0
    assert support['options'].spending_method=='Three-year average'


def test_return_validation_uses_actual_model_and_period_metadata():
    a=run(Options())
    b=run(Options(strategy=STRATEGIES['Small'][1]))
    c=run(Options(strategy=BENCHMARK))
    tab=return_validation_table([('Static',a),('Optimized fixed',b),('70/30',c)],horizon=5)
    assert len(tab)==3
    assert set(tab.Paths)=={1000}
    assert np.isclose(tab.iloc[0]['Simulated median investment CAGR 2027–31 (%)'],a['metrics']['median_investment_cagr_pct'])
    assert np.isclose(tab.iloc[0]['Historical strategy CAGR Sep2011–Aug2026 (%)'],a['metrics']['historical_cagr_pct'])
    peers=peer_comparison('Small',5)
    p=peers.loc[peers.Strategy_ID=='Small_StaticPolicy'].iloc[0]
    assert np.isclose(tab.iloc[0]['Observed peer median 5y to Jun2025 (%)'],100*p['Peer median'])
    assert np.all(tab['Simulated P10 (%)']<=tab['Simulated median investment CAGR 2027–31 (%)'])
    assert np.all(tab['Simulated median investment CAGR 2027–31 (%)']<=tab['Simulated P90 (%)'])
    assert np.allclose(tab['Sim minus historical strategy (pp)'],tab['Simulated median investment CAGR 2027–31 (%)']-tab['Historical strategy CAGR Sep2011–Aug2026 (%)'])


def test_dashboard_policy_and_validation_ui():
    from pathlib import Path
    s=(Path(__file__).parent/'app.py').read_text()
    assert s.count("'Five-year average spending'")>=3
    assert "spending_ui=st.selectbox" not in s
    assert "Baseline spending rule" in s
    assert "return_validation_table(cases,horizon=5)" in s
    assert 'Current-assets spending' not in s
    assert "if page=='Stress testing & policies':" in s
