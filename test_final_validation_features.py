"""Independent validation-focused regression checks, Nov 30."""
from forward_model import Options,run
from analysis_helpers import simulation_historical_risk_check


def test_simulated_and_historical_volatility_are_distinct_and_auditable():
    result=run(Options())
    frame=simulation_historical_risk_check([('Small Static',result)])
    assert frame.shape[0]==1
    assert int(frame.iloc[0]['Simulated return sample (path-years)'])==5000
    assert int(frame.iloc[0]['Historical return sample (months)'])==180
    assert 0 < frame.iloc[0]['Historical strategy annualized volatility (%)'] < 50
    assert 0 < frame.iloc[0]['Simulated annual-return volatility (%)'] < 50


def test_short_liquidity_deadline_exposes_separately_reported_risk():
    default=run(Options(initial_m=3000,strategy='Large_StaticPolicy',
                        scenario='Prolonged downturn & liquidity pressure',deadline_months=3))
    tight=run(Options(initial_m=3000,strategy='Large_StaticPolicy',
                      scenario='Prolonged downturn & liquidity pressure',deadline_months=1))
    assert default['metrics']['unpaid_payout_probability_pct']==0.0
    assert tight['metrics']['unpaid_payout_probability_pct']>5.0
    assert tight['metrics']['max_accounting_residual_m']<1e-7
