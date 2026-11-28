"""Selected regression checks for the four-section research dashboard."""
import ast
from dataclasses import replace
from pathlib import Path
import re
import numpy as np

from forward_model import ASSETS, STRATEGIES, BENCHMARK, Options, run
from analysis_helpers import (portfolio_exposures, historical_risk, peer_comparison,
    diagnostic_table, size_comparison, strategy_stress_deltas, preferred_strategy)

ROOT=Path(__file__).parent
APP=(ROOT/'app.py').read_text(encoding='utf-8')


def test_four_sections_and_original_visual_features():
    tree=ast.parse(APP)
    a={node.targets[0].id:node.value for node in tree.body if isinstance(node,ast.Assign)
       and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)}
    labels=ast.literal_eval(a['PAGE_SUBTITLES'])
    assert list(labels)==['Overview','Portfolio analysis','Payout risk','Stress testing & policies']
    for marker in ('model-brand','model-kpi','model-section-helper','model_input_bar_v13',
                   "appearance","[1000,5000,10000]",'Model guide · methodology and limitations'):
        assert marker in APP
    assert not re.search(r'\b(?:R'+str(1)+'|R'+str(2)+'|R'+str(3)+')\b',APP)


def test_peer_data_and_matched_periods():
    for size in ('Small','Large'):
        d=peer_comparison(size,5)
        assert len(d)==4
        assert set(d['Horizon years'])=={5}
        assert set(d['Window'])=={'2020-07 to 2025-06'}
        assert np.isfinite(d['Peer median'].to_numpy(float)).all()
        assert np.isfinite(d['Strategy return'].to_numpy(float)).all()
        assert np.all(d['Peer P25'] <= d['Peer median'])
        assert np.all(d['Peer median'] <= d['Peer P75'])


def test_investment_mix_and_historical_risk():
    assert len(ASSETS)==17
    for size in ('Small','Large'):
        w=portfolio_exposures(size)
        assert len(w)==4
        assert np.all(w['Private equity + venture (%)'].between(0,100))
        assert np.all(w['Qualifying liquid share (%)'].between(0,100))
        assert np.all(w['Annual capital-call proxy (%)']>=0)
        risk=historical_risk(size)
        assert len(risk)==4
        assert np.all(risk.Months==180)
        assert np.all(risk['Annualized volatility (%)']>=0)


def test_cashflow_integrity_and_research_comparison():
    baseline=run(Options(paths=1000))
    enrollment=run(Options(paths=1000,scenario='10% enrollment decline'))
    response=run(Options(paths=1000,scenario='10% enrollment decline',policy='Request extra enrollment support'))
    assert baseline['metrics']['max_accounting_residual_m']<1e-6
    assert enrollment['metrics']['max_accounting_residual_m']<1e-6
    assert response['metrics']['max_accounting_residual_m']<1e-6
    assert enrollment['annual_detail'].net_tuition_revenue.mean()<baseline['annual_detail'].net_tuition_revenue.mean()
    assert response['annual_detail'].extra_support_requested.sum()>0
    assert enrollment['annual_detail'].extra_support_requested.sum()==0
    assert response['annual_detail'].extra_support_paid.sum()>=0
    data=[('Static Policy · Baseline',baseline),('Static Policy · Stress response',response)]
    diff=strategy_stress_deltas(data)
    assert len(diff)==1
    assert abs(diff.iloc[0]['Change in unpaid payout risk (pp)']-(response['metrics']['unpaid_payout_probability_pct']-baseline['metrics']['unpaid_payout_probability_pct']))<1e-8
    assert len(diagnostic_table(data))==2
    assert preferred_strategy([('Static Policy',baseline)]).iloc[0]['Strategy']=='Static Policy'


def test_endowment_size_normalization():
    small=run(Options(paths=1000))
    large=run(Options(paths=1000,initial_m=3000.,strategy=STRATEGIES['Large'][0]))
    comp=size_comparison([('Small',small),('Large',large)])
    assert len(comp)==2
    assert abs(comp.iloc[0]['Median ending real wealth / initial (%)']-
               100*small['metrics']['median_ending_real_m']/150)<1e-8
    assert (comp['Median annualized portfolio return (%)']>0).all()
    assert large['metrics']['max_accounting_residual_m']<1e-6
