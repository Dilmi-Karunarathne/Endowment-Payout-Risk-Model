"""Flexible institution cohort mapping and permanently visible v4-style controls."""
from dataclasses import replace
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from forward_model import Options, STRATEGIES, cohort_for_size, institutional, run

ROOT=Path(__file__).parent


def test_all_seven_boundaries_are_continuous():
    cases={.1:'Under-50M',50:'Under-50M',50.01:'51M-100M',100:'51M-100M',
           100.01:'101M-250M',150:'101M-250M',250:'101M-250M',
           250.01:'251M-500M',500:'251M-500M',500.01:'501M-1B',
           1000:'501M-1B',1000.01:'1B-5B',3000:'1B-5B',5000:'1B-5B',5000.01:'Over-5B'}
    for amount, expected in cases.items():
        assert cohort_for_size(amount)==expected
    for invalid in (0,-1,float('nan'),float('inf')):
        with pytest.raises(ValueError,match='positive finite'):
            cohort_for_size(invalid)


def test_all_source_cohorts_have_three_percentiles_per_type():
    profiles=pd.read_csv(ROOT/'data/institutional_profiles.csv')
    assert len(profiles)==42
    assert profiles.cohort.nunique()==7
    assert set(profiles.institution_type)=={'Private','Public'}
    assert (profiles.groupby(['cohort','institution_type']).scenario.nunique()==3).all()
    assert set(profiles.scenario)=={'Low','Base','High'}
    samples=pd.read_csv(ROOT/'data/institutional_profile_sample_sizes.csv')
    assert len(samples)==7*2*12
    assert samples.parameter.nunique()==12


def test_two_reference_cases_preserve_source_values():
    expected={
        ('Private',150.):(.04897258021797972,.5017361978714129,.0979527048361908,.01681839899582945),
        ('Public',150.):(.04033843130808868,2.861526321428182,.0130566069627144,.03911676539401057),
        ('Private',3000.):(.04521514285929962,.2578769122970921,.155285032746873,.01530031045975157),
        ('Public',3000.):(.03757861294489494,.9320857074979437,.02768199702756985,.02607017151907113),
    }
    for (type_,amount),target in expected.items():
        data=institutional(Options(institution=type_,initial_m=amount))
        assert data['cohort']==cohort_for_size(amount)
        np.testing.assert_allclose([data['effective_spending_rate'],data['expenses_to_endowment_ratio'],
            data['support_ratio'],data['gift_rate']],target,atol=1e-13,rtol=0)


def test_intermediate_endowment_simulation_uses_matching_cohort():
    for amount in (75.,325.,750.,1500.,6000.):
        option=Options(initial_m=amount,strategy=STRATEGIES['Small' if amount<=500 else 'Large'][0],paths=1000)
        result=run(option)
        assert result['metrics']['max_accounting_residual_m'] < 1e-6
        assert institutional(option)['cohort']==cohort_for_size(amount)
        assert result['options'].initial_m==amount


def test_base_favorable_unfavorable_controls_and_collapsed_optional_panels():
    app=(ROOT/'app.py').read_text()
    assert "['Base','Favorable','Unfavorable']" in app
    assert "['Low (P25)'" not in app
    assert "st.number_input('Initial endowment ($M)'" in app
    assert "with st.expander('Review and edit additional assumptions',expanded=False)" in app
    assert "with st.expander('Model guide · methodology and limitations',expanded=False)" in app
    assert "with st.expander('Review applied settings before running',expanded=False)" in app
    assert "with st.expander('View precomputed 5,000-path reference results'" not in app
    assert 'render_bottom_panels()' in app
    assert 'Why did the endowment change?' in app
    assert 'Mean annual cash flows — dollars added and distributed ($M)' in app
    assert 'mean_nominal_endowment_m' in app
    assert "st.markdown('**Spending policy**')" in app
    assert "st.markdown('**Liquidity & funding**')" in app
    assert "st.markdown('**Simulation settings**')" in app
    assert "st.session_state.get('initial_cohort_v18'" not in app


def test_favorable_profile_direction_is_cohort_specific():
    for amount in (35.,150.,750.,3000.,8000.):
        for inst in ('Private','Public'):
            options=Options(initial_m=amount,institution=inst)
            base=institutional(options)
            favorable=institutional(replace(options,profile='Low',profile_mode='Favorable / Base / Unfavorable'))
            unfavorable=institutional(replace(options,profile='High',profile_mode='Favorable / Base / Unfavorable'))
            assert favorable['gift_rate'] >= base['gift_rate'] >= unfavorable['gift_rate']
            assert favorable['annual_expense_growth'] <= base['annual_expense_growth'] <= unfavorable['annual_expense_growth']
            assert favorable['effective_spending_rate']==base['effective_spending_rate']==unfavorable['effective_spending_rate']
