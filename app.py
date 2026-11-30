"""Four-section Streamlit dashboard retaining the original v4 design style.
The dashboard uses the 17-asset forward model, fixed three-year-average baseline
spending, stress-only policy experiments, and explicitly qualified return checks.
"""
from dataclasses import asdict, replace
from html import escape
from pathlib import Path
from io import BytesIO
import json
import zipfile
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import streamlit as st
from forward_model import (Options, STRATEGIES, BENCHMARK, NAMES,
                              group, cohort_for_size, COHORT_DISPLAY, FIVE_YEAR_RATES,
                              institutional, historical_summary, run)

from analysis_helpers import (portfolio_exposures, historical_risk, peer_comparison,
     diagnostic_table, size_comparison, strategy_stress_deltas, preferred_strategy,
     return_validation_table, simulation_historical_risk_check)

st.set_page_config(page_title='Endowment Planning & Risk', page_icon='🎓', layout='wide',
                   initial_sidebar_state='expanded')

# Appearance is deliberately excluded from the simulation signature: changing the
# color scheme must NEVER change calculations, invalidate results or rerun MC paths.
appearance=st.session_state.get('appearance','Light')
IS_DARK = appearance == 'Dark'
PALETTE = ({
    'bg':'#081629', 'surface':'#14243C','sidebar':'#0C1A30',
    'text':'#F0F5FC', 'muted':'#ABBDD1','border':'#314966',
    'accent':'#70B5FF','teal':'#3FD5C0','warning':'#F7C462','red':'#FF8090',
    'fill':'rgba(118,181,245,0.13)', 'grid':'rgba(150,171,198,0.15)'
} if IS_DARK else {
    'bg':'#F9FBFD', 'surface':'#FFFFFF','sidebar':'#F1F6FC',
    'text':'#142E50','muted':'#5D7089','border':'#DDE7F1',
    'accent':'#286FBB','teal':'#069887','warning':'#AE761A','red':'#B94B56',
    'fill':'rgba(39,102,168,0.11)', 'grid':'rgba(70,98,135,0.14)'
})

# CSS is presentation-only; no financial model input or output is modified.
st.markdown(f"""<style>
:root {{
 --m-bg:{PALETTE['bg']};--m-card:{PALETTE['surface']};--m-side:{PALETTE['sidebar']};
 --m-ink:{PALETTE['text']};--m-muted:{PALETTE['muted']};--m-border:{PALETTE['border']};
 --m-blue:{PALETTE['accent']};--m-teal:{PALETTE['teal']};--m-amber:{PALETTE['warning']};
}}
.stApp,[data-testid='stAppViewContainer'] {{background:var(--m-bg);color:var(--m-ink);}}
[data-testid='stHeader'] {{background:var(--m-bg);}}
[data-testid='stSidebar'] {{background:var(--m-side);border-right:1px solid var(--m-border);}}
[data-testid='stSidebar'] * {{color:var(--m-ink);}}
[data-testid='stSidebar'] .stMarkdown p {{font-size:.93rem;}}
[data-testid='stSidebar'] [data-testid='stRadio'] [role='radiogroup'] label {{
 padding:9px 12px;border-radius:10px;transition:background .15s ease;
}}
[data-testid='stSidebar'] [data-testid='stRadio'] [role='radiogroup'] label:has(input:checked) {{
 background:linear-gradient(115deg,#2869BA,#1E508C);}}
[data-testid='stSidebar'] [data-testid='stRadio'] [role='radiogroup'] label:has(input:checked) p {{color:#FFFFFF!important;font-weight:700;}}
[data-testid='stSidebar'] [data-testid='stRadio'] [role='radiogroup'] label:has(input:checked) input {{accent-color:#fff;}}
[data-baseweb='select'] > div,[data-baseweb='input'] > div,[data-baseweb='textarea'] > div {{
 background:var(--m-card)!important;border-color:var(--m-border)!important;color:var(--m-ink)!important;
 border-radius:9px!important;}}
[data-baseweb='select'] input,[data-baseweb='input'] input,[data-baseweb='select'] span,
[data-baseweb='select'] div[role='combobox'],[data-testid='stNumberInput'] input {{color:var(--m-ink)!important;}}
[data-testid='stNumberInput'] input {{background:var(--m-card)!important;}}
[data-testid='stWidgetLabel'] p {{font-weight:650;font-size:.83rem;}}
[data-testid='stExpander'] {{background:var(--m-card);border-radius:12px;border-color:var(--m-border)!important;}}
[data-testid='stTabs'] button[role='tab'][aria-selected='true'] {{color:var(--m-blue)!important;}}
.block-container {{max-width:1640px;padding:1.85rem 2.3rem 4rem;}}
h1,h2,h3,h4,p,.stMarkdown {{color:var(--m-ink);}}
h1,h2,h3 {{letter-spacing:-.025em;}}
[data-testid='stCaptionContainer'],[data-testid='stCaptionContainer'] p {{color:var(--m-muted)!important;}}
[data-testid='stMetric'] {{background:var(--m-card);border:1px solid var(--m-border);border-radius:14px;
 padding:17px 18px;}}
[data-testid='stMetricLabel'] p {{color:var(--m-muted)!important;font-size:.82rem!important;}}
[data-testid='stMetricValue'] div {{color:var(--m-ink)!important;font-weight:760;}}
[data-testid='stDataFrame'],[data-testid='stPlotlyChart'] {{background:var(--m-card);
 border-radius:12px;border:1px solid var(--m-border);padding:6px;}}
[data-testid='stVerticalBlockBorderWrapper'] > div {{border-color:var(--m-border)!important;
 background:var(--m-card);border-radius:13px;}}
[data-testid='stBaseButton-primary'] {{background:#2470C7!important;border-radius:9px;
 border:1px solid #2470C7!important;font-weight:720;color:#FFF!important;min-height:2.45rem;}}
[data-testid='stBaseButton-primary']:hover {{background:#1B5EAA!important;}}
[data-testid='stSidebar'] hr {{border-color:var(--m-border);}}
.model-brand {{font-size:1.32rem;font-weight:780;line-height:1.17;letter-spacing:-.03em;
 border-left:4px solid #328EF2;padding:6px 0 6px 13px;margin:8px 0 10px;}}
.model-brand-subtitle {{font-size:.8rem;color:var(--m-muted);line-height:1.5;margin:2px 0 20px;}}
.model-page-title {{font-size:2.30rem;font-weight:800;letter-spacing:-.045em;line-height:1.12;
 color:var(--m-ink);margin:2px 0 9px;}}
.model-page-subtitle {{font-size:.96rem;color:var(--m-muted);line-height:1.55;margin-bottom:20px;}}
.model-section-caption {{font-size:.82rem;color:var(--m-muted);margin:9px 0;}}
.model-fixed-control {{border:1px solid var(--m-border);background:var(--m-bg);border-radius:9px;
 padding:11px 10px;min-height:42px;line-height:1.22;font-size:.84rem;color:var(--m-ink);}}
.model-fixed-label {{font-size:.79rem;font-weight:650;margin:0 0 8px;color:var(--m-ink);}}
.model-kpi {{background:linear-gradient(115deg,var(--m-card),var(--kpi-tint));border:1px solid var(--m-border);border-radius:15px;
 padding:18px 17px;min-height:147px;position:relative;overflow:hidden;
 box-shadow:0px 6px 16px rgba(21,52,87,.035);}}
.model-kpi::before {{content:'';position:absolute;top:0;bottom:0;left:0;width:4px;background:var(--kpi-color);}}
.model-kpi-top {{display:flex;align-items:center;gap:9px;min-height:29px;}}
.model-kpi-icon {{display:flex;align-items:center;justify-content:center;flex:0 0 29px;
 height:29px;border-radius:8px;background:var(--kpi-tint);color:var(--kpi-color);
 font-size:1.05rem;font-weight:750;}}
.model-kpi-label {{font-size:.80rem;line-height:1.25;font-weight:800;letter-spacing:.009em;}}
.model-kpi-value {{font-size:clamp(1.5rem,2.4vw,2.18rem);line-height:1.17;
 font-weight:790;letter-spacing:-.04em;margin:12px 0 7px;white-space:nowrap;}}
.model-kpi-detail {{font-size:.75rem;line-height:1.4;color:var(--m-muted);}}
.model-read-guide {{border:1px solid var(--m-border);border-radius:14px;background:var(--m-card);
 padding:20px 22px;min-height:385px;}}
.model-guide-title {{font-size:1.17rem;font-weight:760;letter-spacing:-.02em;margin-bottom:17px;}}
.model-guide-entry {{display:flex;gap:12px;padding:12px 0;
 border-bottom:1px solid var(--m-border);}}
.model-guide-entry:last-child {{border-bottom:0;}}
.model-guide-number {{background:{'#244A79' if IS_DARK else '#DCEBFA'};
 color:{'#B6DCFF' if IS_DARK else '#165D9A'};width:28px;height:28px;border-radius:9px;
 text-align:center;line-height:28px;flex:0 0 28px;font-weight:800;}}
.model-guide-body {{font-size:.84rem;line-height:1.47;color:var(--m-muted);}}
.model-guide-body strong {{color:var(--m-ink);}}
.model-takeaway {{background:var(--m-side);border:1px solid var(--m-border);border-radius:12px;
 padding:14px 17px;margin:15px 0;}}
.model-takeaway strong {{color:var(--m-ink);}}
.model-takeaway p {{font-size:.83rem!important;margin:5px 0!important;
 color:var(--m-muted)!important;}}
.model-about {{border:1px solid var(--m-border);border-radius:11px;padding:13px 14px;
 background:var(--m-card);color:var(--m-muted);font-size:.78rem;line-height:1.55;}}
.model-about strong {{color:var(--m-ink);}}
@media(max-width:950px) {{
 .block-container {{padding:1rem .8rem 2rem;}}
 .model-page-title {{font-size:1.72rem;}}
 .model-kpi {{min-height:130px;}}
 .model-kpi-value {{font-size:1.55rem;}}
}}
/* v13: executive layout, visually aligned with supplied light/dark references */
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] {{gap:3px!important;}}
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label {{
  width:100%;padding:11px 14px!important;border-radius:11px!important;
  min-height:43px;gap:0!important;cursor:pointer;border:1px solid transparent;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label [data-testid="stMarkdownContainer"] p {{
  font-size:.94rem!important;font-weight:520!important;letter-spacing:-.005em;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label div:has(> input[type="radio"]),
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label input[type="radio"] {{
  display:none!important;width:0!important;margin:0!important;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) {{
  background:linear-gradient(120deg,#2D79C6,#245897)!important;
  box-shadow:0 2px 8px rgba(27,81,149,.10);
}}
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) p {{
  color:white!important;font-weight:760!important;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:hover:not(:has(input:checked)) {{
  background:rgba(80,139,202,.11)!important;
}}
[data-testid="stSidebar"] {{min-width:245px;}}
.block-container {{max-width:1800px!important;padding:1.15rem 2rem 3rem!important;}}
.model-page-title {{font-size:clamp(2rem,3vw,3rem);letter-spacing:-.045em;margin:2px 0 7px;}}
.model-page-subtitle {{font-size:.98rem;margin-bottom:13px;}}
.model-brand {{font-size:1.43rem;line-height:1.20;margin-top:3px;}}
.model-brand-subtitle {{font-size:.80rem;margin-bottom:23px;}}
/* the native widgets remain functional; styles change presentation only */
.st-key-model_input_bar_v13 [data-testid="stVerticalBlockBorderWrapper"] > div {{
  background:var(--m-card)!important;border:1px solid var(--m-border)!important;
  padding:2px 7px 0!important;box-shadow:0 5px 20px rgba(12,46,91,.035);
}}
.st-key-model_input_bar_v13 [data-testid="stWidgetLabel"] p,
.st-key-model_input_bar_v13 .model-fixed-label {{
  font-size:.74rem!important;text-transform:uppercase;letter-spacing:.025em;font-weight:760!important;white-space:nowrap!important;
}}
.st-key-model_input_bar_v13 [data-baseweb="select"] > div,
.st-key-model_input_bar_v13 [data-baseweb="input"] > div {{
  min-height:43px!important;border:1px solid var(--m-border)!important;
}}
.st-key-model_input_bar_v13 [data-testid="stButton"] button {{min-height:44px;white-space:nowrap;}}
.st-key-model_input_bar_v13 [data-baseweb="tag"] {{background:var(--m-side)!important;}}
.st-key-model_input_bar_v13 [data-baseweb="tag"] span {{color:var(--m-ink)!important;font-weight:640!important;}}
.model-section-helper {{border:1px solid var(--m-border);border-radius:10px;
 background:var(--m-side);color:var(--m-ink);
 display:flex;gap:13px;align-items:flex-start;padding:12px 16px;margin:3px 0 14px;
 font-size:.83rem;line-height:1.5;}}
.model-section-helper strong {{flex:0 0 187px;font-size:.85rem;}}
.model-section-helper .helper-mark {{font-size:1.06rem;color:var(--m-blue);font-weight:800;}}
.model-selection-hint {{color:var(--m-muted);font-size:.79rem;padding:2px 4px 4px;}}
.model-waiting {{font-size:.83rem;color:var(--m-muted);border:1px dashed var(--m-border);
 background:var(--m-card);border-radius:10px;padding:11px 15px;margin:2px 0 15px;}}
.model-chart-placeholder {{min-height:248px;display:flex;align-items:center;justify-content:center;
 text-align:center;color:var(--m-muted);font-size:.86rem;padding:18px;}}

.model-kpi {{min-height:155px;padding:18px 17px;background:linear-gradient(115deg,var(--m-card),var(--kpi-tint));}}
.model-kpi-label {{font-size:.77rem;}}
.model-kpi-value {{font-size:clamp(1.65rem,2.6vw,2.4rem);}}
.model-kpi-icon {{flex:0 0 43px;height:43px;font-size:1.45rem;}}
.model-read-guide {{min-height:400px;padding:19px 20px;}}
.model-guide-entry {{padding:11px 0;}}
.model-guide-title {{font-size:1.24rem;}}
.st-key-overview_chart_v13 [data-testid="stPlotlyChart"] {{border:0!important;padding:0!important;}}
.model-about {{margin-top:3px;}}
@media(max-width:1050px) {{
 .block-container {{padding:1rem 1.1rem 2rem!important;}}
 .model-section-helper {{flex-wrap:wrap;gap:5px;}}
 .model-section-helper strong {{flex-basis:auto;}}
}}
</style>""", unsafe_allow_html=True)

PLOT_TEMPLATE = 'plotly_dark' if IS_DARK else 'plotly_white'
PLOT_COLORS = ['#438CD6','#0CA99A','#E2A346','#B76BBB','#E36C72','#6B85B7',
               '#F39B72','#8A74C1','#6DB5A1','#989DB1']


def style_figure(fig, title, ylabel, height=340):
    fig.update_layout(title=dict(text=title,font=dict(size=17,color=PALETTE['text'])),
        template=PLOT_TEMPLATE, height=height, paper_bgcolor=PALETTE['surface'],
        plot_bgcolor=PALETTE['surface'],font=dict(color=PALETTE['text'],size=12),
        colorway=PLOT_COLORS,margin=dict(l=18,r=20,t=58,b=67),
        yaxis_title=ylabel, legend=dict(orientation='h',y=-.30,x=0),
        xaxis=dict(showgrid=False), yaxis=dict(gridcolor=PALETTE['grid'],zerolinecolor=PALETTE['grid']))
    return fig



def card(label,value,detail,icon,color,tint):
    st.markdown(f'<div class="model-kpi" style="--kpi-color:{color};--kpi-tint:{tint}">'
      f'<div class="model-kpi-top"><span class="model-kpi-icon">{escape(icon)}</span>'
      f'<span class="model-kpi-label">{escape(label)}</span></div>'
      f'<div class="model-kpi-value">{escape(value)}</div>'
      f'<div class="model-kpi-detail">{escape(detail)}</div></div>',unsafe_allow_html=True)


def line_chart(series,field,title,ytitle,percent=False,display_labels=True):
    fig=go.Figure()
    # Plotly styling is identical to the original v4 helper.
    for i,(name,c) in enumerate(series):
        frame=c['yearly']
        vals=frame[field].to_numpy(float)
        color=PLOT_COLORS[i%len(PLOT_COLORS)]
        fig.add_trace(go.Scatter(x=frame.year,y=vals,name=name,
            mode='lines+markers+text' if display_labels else 'lines+markers',
            text=[f'{x:,.2f}' for x in vals] if display_labels else None,
            textposition='top center',textfont=dict(color=color,size=10),
            line=dict(color=color,width=3,dash='dash' if '70/30' in name else 'solid')))
    style_figure(fig,title,ytitle,height=350)
    fig.update_xaxes(dtick=1)
    st.plotly_chart(fig,width='stretch')


def wealth_chart(res,start,band=True):
    y=res['yearly'];x=['Today']+list(y.year.astype(str))
    f=go.Figure()
    if band:
        # The updated investment engine retains path-year observations; compute the actual
        # percentile band instead of substituting the median for both tails.
        values=res['annual_detail'].groupby('year')['real_endowment']
        p10=values.quantile(.10).reindex(y.year).to_numpy(float)
        p90=values.quantile(.90).reindex(y.year).to_numpy(float)
        f.add_trace(go.Scatter(x=x,y=[start]+p90.tolist(),mode='lines',line=dict(width=0),showlegend=False))
        f.add_trace(go.Scatter(x=x,y=[start]+p10.tolist(),mode='lines',line=dict(width=0),
            fill='tonexty',fillcolor=PALETTE['fill'],name='Middle 80% of outcomes'))
    median_values=[start]+y.median_real_endowment_m.tolist()
    f.add_trace(go.Scatter(x=x,y=median_values,
        mode='lines+markers+text',text=[f'{v:,.2f}' for v in median_values],
        textposition='top center',textfont=dict(size=11,color=PALETTE['accent']),
        name='Median real endowment',line=dict(color=PALETTE['accent'],width=3)))
    style_figure(f,'Real endowment — range of outcomes','Inflation-adjusted endowment ($M)',height=355)
    return f


def kpis(res):
    m=res['metrics']
    cc=st.columns(4,gap='small')
    vals=[('ENDING REAL ENDOWMENT',f"${m['median_ending_real_m']:,.1f}M",
            'Median purchasing power in 2031 · includes restricted gifts','▤','#2F7BC9','rgba(47,123,201,.12)'),
          ('UNPAID PAYOUT RISK',f"{m['unpaid_payout_probability_pct']:.1f}%",
            'Chance any scheduled payout is not fully funded','⬡','#C18D28','rgba(193,141,40,.14)'),
          ('MINIMUM LIQUIDITY BUFFER',f"{m['median_min_liquidity_buffer_x']:.2f}×",
            'Median of path-minimum liquid assets ÷ annual funding need','◈','#13A28E','rgba(19,162,142,.13)'),
          ('EXPECTED SHORTFALL (95%)',f"{m['purchasing_power_es95_pct']:.1f}%",
            'Mean real principal loss in the worst 5%','▥','#7E69D1','rgba(126,105,209,.12)')]
    for col,args in zip(cc,vals):
        with col: card(*args)


def table_for(cases):
    rows=[]
    for name,c in cases:
        m=c['metrics']
        rows.append({'Strategy':NAMES[c['options'].strategy], 'Scenario':name,
          'Median annualized return (%)':m['median_investment_cagr_pct'],
          'Historical portfolio net CAGR (%)':m['historical_cagr_pct'],
          'Unpaid payout probability (%)':m['unpaid_payout_probability_pct'],
          'Median minimum liquidity buffer (×)':m['median_min_liquidity_buffer_x'],
          'Median ending real endowment ($M)':m['median_ending_real_m'],
          'Payout-eligible principal erosion (%)':m['eligible_erosion_probability_pct'],
          'Any institutional support gap (%)':m['support_gap_probability_pct'],
          'Purchasing-power ES95 (%)':m['purchasing_power_es95_pct'],
          'Mean cumulative real payouts ($M)':m['mean_cumulative_real_payout_m']})
    return pd.DataFrame(rows)


def assumptions_table(opts):
    d=institutional(opts)
    names={'effective_spending_rate':'Spending policy (%)',
      'expenses_to_endowment_ratio':'Operating expenses / initial endowment (%)',
      'annual_expense_growth':'Expense growth (%)','gift_rate':'Restricted gift rate (%)',
      'support_ratio':'Operating-support requirement ratio (%)',
      'net_tuition_growth':'Net tuition growth (%)', 'enrollment_growth':'Enrollment growth (%)',
      'tuition_discount_rate':'Tuition discount (%)'}
    return pd.DataFrame([{'Assumption':v,'Value':f'{d[k]*100:.2f}%'} for k,v in names.items()])


def all_exports(cases,tab):
    b=BytesIO()
    with zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('comparison.csv',tab.to_csv(index=False))
        z.writestr('run_settings.json',json.dumps([asdict(c['options']) for _,c in cases],indent=2))
        for i,(name,c) in enumerate(cases,1):
            z.writestr(f'{i:02d}_annual_summary.csv',c['yearly'].to_csv(index=False))
            z.writestr(f'{i:02d}_path_years.csv',c['annual_detail'].to_csv(index=False))
    return b.getvalue()


# Four focused navigation areas, preserving v4 visual design and original sidebar.
PAGE_SUBTITLES={
 'Overview':'Set institution, portfolio and simulation inputs. Baseline payouts use the three-year average.',
 'Portfolio analysis':'Compare 1,000-path investment returns with historical strategy and university endowment benchmarks.',
 'Payout risk':'Understand scheduled payout reliability, liquidity, principal erosion and downside purchasing-power risk.',
 'Stress testing & policies':'Test market, liquidity and enrollment shocks; compare responses and investment choices.',
}
SECTION_HELP={
 'Overview':'Choose main inputs. Expand additional assumptions when needed; the model guide and applied settings are also optional panels at the end.',
 'Portfolio analysis':'Historical endowment comparisons use matched historical periods. Forward outcomes use matched simulated market paths.',
 'Payout risk':'Focus on four core measures. Expand the technical diagnostics only when needed.',
 'Stress testing & policies':'Compare baseline and stress with identical sampled market draws. Optional policy responses may change payout capacity and portfolio preference.',
}
with st.sidebar:
    st.markdown('<div class="model-brand">Endowment Planning<br>&amp; Risk Model</div>',unsafe_allow_html=True)
    st.markdown('<div class="model-brand-subtitle">University endowment analytics<br>Investment · Payouts · Liquidity · Risk</div>',unsafe_allow_html=True)
    pages=list(PAGE_SUBTITLES)
    labels={'Overview':'⌂   Overview','Portfolio analysis':'▥   Portfolio analysis',
       'Payout risk':'⬡   Payout risk','Stress testing & policies':'ϟ   Stress testing & policies'}
    page=st.radio('Navigation',pages,index=0,format_func=lambda p:labels[p],label_visibility='collapsed',key='page_v16')
    st.divider()
    st.markdown('**APPEARANCE**')
    st.radio('Color theme',['Light','Dark'],horizontal=True,label_visibility='collapsed',key='appearance',
        help='The appearance setting does not affect simulation results.')
    st.divider()
    st.markdown('<div class="model-about"><strong>About this model</strong><p>Five-year Monte Carlo projection of investment returns, scheduled payouts and liquidity. Institutional budget variables support separate stress and support-gap analysis.</p>Illustrative outcomes; not investment forecasts.</div>',unsafe_allow_html=True)

st.markdown(f'<h1 class="model-page-title">{"Model overview" if page=="Overview" else page}</h1>'
    f'<div class="model-page-subtitle">{PAGE_SUBTITLES[page]}</div>',unsafe_allow_html=True)
st.markdown('<div class="model-section-helper"><span class="helper-mark">ⓘ</span><strong>What this section tells you</strong><span>'+
    escape(SECTION_HELP[page])+'</span></div>',unsafe_allow_html=True)

# The input bar keeps its original visual style. The endowment is numeric and
# cohort mapping is automatic; render the endowment input first so changing
# between small/large portfolio strategy sets is never one rerun behind.
with st.container(border=True,key='model_input_bar_v13'):
    cols=st.columns([1.02,1.24,2.45,1.33,.85,1.16],gap='small',vertical_alignment='bottom')
    with cols[3]:
        initial=st.number_input('Initial endowment ($M)',min_value=0.01,max_value=1000000.0,
            value=150.0,step=10.0,format='%.2f',key='initial_endowment_m_v19',
            help='Enter any positive starting amount in USD millions. Institutional ratios are automatically drawn from the matching one of seven observed endowment-size cohorts.')
    size_group=group(initial)
    size_strategies=STRATEGIES[size_group]+(BENCHMARK,)
    strategy_labels={k:(f'{NAMES[k]} ({size_group.lower()})' if k!=BENCHMARK else NAMES[k]) for k in size_strategies}
    with cols[0]:
        institution=st.selectbox('Institution type',['Private','Public'],key='institution_v12')
    with cols[1]:
        profile_choice=st.selectbox('Institutional profile',
            ['Base','Favorable','Unfavorable'],key='institution_profile_v19',
            help='Base uses each cohort median. Favorable and Unfavorable combine favorable/unfavorable observed percentile directions for selected institutional ratios; the baseline spending rate remains the cohort median.')
    with cols[2]:
        if page=='Portfolio analysis':
            selected_strategies=st.multiselect('Three strategies to compare',size_strategies,
                default=list(STRATEGIES[size_group]),max_selections=3,format_func=lambda k:strategy_labels[k],
                key='three_strategies_v19_'+size_group,help='Three size-specific strategies; the 70/30 benchmark can also be overlaid.')
        else:
            selected_strategies=[st.selectbox('Investment strategy',size_strategies,
                format_func=lambda k:strategy_labels[k],key='single_strategy_v19_'+size_group)]
    with cols[4]:
        paths=st.selectbox('Simulations',[1000,5000,10000],format_func=lambda x:f'{x:,}',key='paths_v12')
    with cols[5]:
        is_valid=(len(selected_strategies)==3 if page=='Portfolio analysis' else len(selected_strategies)==1)
        run_clicked=st.button('▶ Compare three' if page=='Portfolio analysis' else '▶ Run analysis',
            type='primary',width='stretch',disabled=not is_valid,key='run_v16')
    st.markdown('<div class="model-selection-hint">'
        +('Choose three portfolios plus an optional 70/30 overlay. ' if page=='Portfolio analysis' else 'Run the selected portfolio. ')
        +f'Institutional cohort: {COHORT_DISPLAY[cohort_for_size(initial)]} · {size_group} portfolio strategies · '
        +'Baseline spending rule: 3-year average · 2027–2031 · USD millions.</div>',unsafe_allow_html=True)

if profile_choice=='Favorable': profile,pmode='Low','Favorable / Base / Unfavorable'
elif profile_choice=='Unfavorable': profile,pmode='High','Favorable / Base / Unfavorable'
else: profile,pmode='Base','Raw percentiles'

# Collapsed by default for a compact Overview; cards remain editable when expanded.
with st.expander('Review and edit additional assumptions',expanded=False):
    st.caption('The baseline spending base is always the three-year average. Operating-budget inputs are used for support-gap analysis and optional enrollment stress—not to directly set the planned or liquidity-constrained payout.')
    a1,a2,a3=st.columns([1.05,1.05,1.1],gap='medium',vertical_alignment='top')
    with a1:
        with st.container(border=True):
            st.markdown('**Spending policy**')
            override_rate=st.checkbox('Override annual spending rate',value=False,key='rate_toggle_v16')
            rate_percent=st.number_input('Annual spending rate (%)',3.0,5.0,4.5,step=.1,
                disabled=not override_rate,key='annual_rate_v16')
            st.caption('Baseline rule: 3-year average · 3%–5% annual payout collar.')
    with a2:
        with st.container(border=True):
            st.markdown('**Liquidity & funding**')
            reserve=st.number_input('Protected reserve (× annual payout)',min_value=0.,max_value=3.,value=1.,step=.25,key='reserve_v16')
            deadline=st.selectbox('Asset-sale deadline (months)',[1,3,12],index=1,key='deadline_v16')
    with a3:
        with st.container(border=True):
            st.markdown('**Simulation settings**')
            seed=st.number_input('Monte Carlo seed',min_value=0,max_value=999999,value=42,step=1,key='seed_v16')
            if page=='Portfolio analysis':
                show_benchmark=st.checkbox('Overlay 70/30 benchmark',value=True,key='benchmark_v16')
            else:
                show_benchmark=True
            st.caption('Use the same seed for a matched comparison.')
    if page=='Stress testing & policies':
        with st.container(border=True):
            st.markdown('**Enrollment stress assumptions — stress testing only**')
            enrollment=st.slider('Enrollment decline (%)',0,30,10,key='enrollment_v16')
            st.caption('Research-supported response: private tuition losses are phased 60% in year one and 100% in year two; public losses occur in one year. Operating expenses are held flat in the drop year, then grow at the cohort Base rate from the lower level. The funding gap is tuition lost minus avoided expense growth.')
            st.caption('Additional support is funded only if explicitly selected and within the 5% total payout ceiling and available liquidity.')
    else:
        enrollment=10
    st.caption('Optimized Annual forward targets remain fixed at August 2026 allocations; annual reoptimization has not yet been implemented.')

base=Options(institution=institution,profile=profile,profile_mode=pmode,initial_m=float(initial),
    strategy=selected_strategies[0] if selected_strategies else STRATEGIES[size_group][0],paths=int(paths),
    seed=int(seed),spending_method='Three-year average',
    spending_rate=float(rate_percent)/100 if override_rate else None,
    reserve_years=float(reserve),deadline_months=int(deadline),
    enrollment_decline=float(enrollment)/100)


@st.cache_data(show_spinner=False,max_entries=30)
def cached_run(config):
    return run(config)

# Presentation choices appear after the v4-style top bar, without displacing it.
size_mode=False
stress_mode='Single portfolio: baseline and policy response'
stress='10% enrollment decline'
policy='Keep spending rule'
objective='Payout reliability first'
cohort_strategy='Static Policy'
if page=='Portfolio analysis':
    size_mode=st.checkbox('Compare $150M initial cohort with $3B cohort',value=True,key='size_compare_v18')
    if size_mode:
        st.caption('The default reference comparison uses $150M ($101M–$250M cohort) and $3B ($1B–$5B cohort). You may analyze any initial endowment size separately. The same profile percentile, institution type, market seed and policy settings are used, but expense, tuition, gift and support ratios differ by cohort. This is not a size-only causal experiment.')
    horizon=st.select_slider('Historical peer comparison horizon (years)',options=[1,3,5,10,15],value=5,key='peer_horizon_v16')
if page=='Stress testing & policies':
    mode_choices=['Single portfolio: baseline and policy response',
        'Compare $150M and $3B cohorts under the same stress',
        'Compare all strategies under the same stress']
    stress_mode=st.radio('Analysis scope',mode_choices,horizontal=True,key='stress_scope_v16')
    l,r=st.columns(2)
    with l:
        stress=st.selectbox('Stress scenario',['10% enrollment decline','High inflation & rates','Prolonged downturn & liquidity pressure'],key='stress_case_v16')
    with r:
        response_options=['Keep spending rule','4% spending rate']
        # Five-year policy inputs are supplied only for the two research cohorts.
        if (stress_mode.startswith('Compare $150M') or
            (cohort_for_size(initial),institution) in FIVE_YEAR_RATES):
            response_options.append('Five-year average spending')
        if stress=='10% enrollment decline': response_options.append('Request extra enrollment support')
        policy=st.selectbox('Management response',response_options,key='policy_v16')
    if stress_mode.startswith('Compare $150M'):
        cohort_strategy=st.selectbox('Matched investment strategy family',
            ['Static Policy','Optimized Annual'],key='cohort_strategy_v18',
            help='Compare like-named strategy families; their portfolio weights are still size-specific.')
        st.caption('Both cohorts use the same institution type, profile percentile, random seed and stress. Institutional ratios and size-specific portfolio allocations are different by design.')
    if stress_mode.startswith('Compare all'):
        objective=st.selectbox('Illustrative investment objective',
            ['Payout reliability first','Maximum real wealth','Lowest downside loss'],key='objective_v16')
        st.caption('Reliability-first criteria: ≤1% risk of at least one unpaid planned payout and ≥3× median path-minimum liquidity buffer. This is a screen-level comparison, not an investment recommendation.')

if not is_valid:
    st.warning('Select exactly three strategies for the portfolio comparison.')
    st.stop()

requests=[]
if page=='Portfolio analysis' and size_mode:
    for sz,amt in [('Small',150.),('Large',3000.)]:
        for sid in (STRATEGIES[sz][0],STRATEGIES[sz][-1]):
            requests.append((f'{sz} · {NAMES[sid]}',replace(base,initial_m=amt,strategy=sid)))
elif page=='Portfolio analysis':
    requests=[(NAMES[s],replace(base,strategy=s)) for s in selected_strategies]
    if show_benchmark and BENCHMARK not in selected_strategies:
        requests.append(('70/30 Benchmark',replace(base,strategy=BENCHMARK)))
elif page=='Stress testing & policies':
    if stress_mode.startswith('Compare $150M'):
        for sz,amount in [('Small',150.),('Large',3000.)]:
            sid=STRATEGIES[sz][0 if cohort_strategy=='Static Policy' else -1]
            tag=f'{sz} (${amount:,.0f}M)'
            b=replace(base,initial_m=amount,strategy=sid)
            requests.append((tag+' · Baseline',b))
            requests.append((tag+' · Unchanged stress',replace(b,scenario=stress)))
            if policy!='Keep spending rule':
                requests.append((tag+' · Stress + policy response',replace(b,scenario=stress,policy=policy,
                    spending_method='Five-year average' if policy=='Five-year average spending' else 'Three-year average')))
    elif stress_mode.startswith('Compare all'):
        for sid in STRATEGIES[size_group]:
            tag=NAMES[sid]
            requests.append((tag+' · Baseline',replace(base,strategy=sid)))
            requests.append((tag+' · Stress response',replace(base,strategy=sid,scenario=stress,policy=policy,
                spending_method='Five-year average' if policy=='Five-year average spending' else 'Three-year average')))
    else:
        requests=[('Baseline',base),('Unchanged stress',replace(base,scenario=stress))]
        if policy!='Keep spending rule':
            requests.append(('Stress + policy response',replace(base,scenario=stress,policy=policy,
                spending_method='Five-year average' if policy=='Five-year average spending' else 'Three-year average')))
else: requests=[('Baseline',base)]

def render_bottom_panels():
    """Compact, user-expandable model guide and applied-settings panels."""
    if page=='Overview':
        with st.expander('Model guide · methodology and limitations',expanded=False):
            st.markdown('''**Investment & market paths:** Seventeen asset indices, size-appropriate strategy targets, and historical quarterly asset returns sampled jointly with inflation in four-quarter blocks.

**Baseline spending:** Three-year average × cohort-specific spending rate, subject to a 3%–5% starting-asset collar. New restricted gifts do not fund scheduled payouts.

**Payout funding:** Cash first, then eligible assets subject to redemption timing, capital calls and protected reserves. Planned and actual payouts are not directly determined by the institutional operating budget.

**Separate stress policies:** An empirically specified five-year moving-average rule without a payout collar is available for the $101M–$250M and $1B–$5B cohorts. A separate enrollment-support response is restricted by the 5% collar and market liquidity.

**Enrollment stress:** A 10% tuition shock is phased across two years for Private institutions. Public institutions use a one-year full decline, resolving the source memo's ambiguous one-year-duration versus two-step phase-in. Expenses freeze in the drop year and resume growth from the lower level. Tuition loss less avoided expense growth determines the added funding gap.

**Limitations:** The first-year moving-average history is assumed equal to the initial endowment because prior-year holdings are unavailable; this is especially relevant to the five-year rule. Optimized Annual uses fixed August 2026 weights, not annual reoptimization. Some institutional cohorts have small observed samples.
''')
            st.download_button('Download detailed model guide',
                Path(__file__).with_name('MODEL_GUIDE.md').read_text(encoding='utf-8'),
                file_name='MODEL_GUIDE.md',key='download_model_guide_v19')
    with st.expander('Review applied settings before running',expanded=False):
        st.caption(f'Institution: {institution} · Profile: {profile_choice} · {paths:,} paths per case · '
                   f'Endowment: ${initial:,.2f}M · Cohort: {COHORT_DISPLAY[cohort_for_size(initial)]} · Random seed {seed}')
        st.dataframe(assumptions_table(base),hide_index=True,width='stretch')
        if page=='Portfolio analysis' and size_mode:
            st.markdown('**Institutional assumptions for the two reference comparison sizes**')
            cohort_rows=[]
            for amt in (150.,3000.):
                i=institutional(replace(base,initial_m=amt,strategy=STRATEGIES[group(amt)][0]))
                cohort_rows.append({'Initial endowment':f'${amt:,.0f}M','Institutional cohort':COHORT_DISPLAY[cohort_for_size(amt)],
                    'Spending rate (%)':100*i['effective_spending_rate'],
                    'Operating expenses / endowment (%)':100*i['expenses_to_endowment_ratio'],
                    'Support / operating expenses (%)':100*i['support_ratio'],
                    'Tuition share (%)':100*i['tuition_share'],
                    'Operating-expense growth (%)':100*i['annual_expense_growth'],
                    'Gift rate (%)':100*i['gift_rate']})
            st.dataframe(pd.DataFrame(cohort_rows).round(2),hide_index=True,width='stretch')
        st.caption('Cases to calculate: '+', '.join(n for n,_ in requests))
        if page=='Stress testing & policies':
            st.info('Baseline payouts always use the three-year average and include no enrollment-related extra draw. The optional five-year rule has no collar and its own observed rate, while an extra enrollment-support response is limited by remaining 5% payout headroom and accessible liquidity.')

# Keep page-specific session results and cache. Changing theme never alters run configuration.
signature=json.dumps([(name,asdict(opt)) for name,opt in requests],sort_keys=True)
store_key='four_section_results_'+page
if run_clicked:
    try:
        progress=st.progress(0,text='Calculating matched-market paths…')
        complete=[]
        for i,(name,opt) in enumerate(requests):
            progress.progress(i/max(1,len(requests)),text=f'Running {name} ({i+1}/{len(requests)})…')
            res=cached_run(opt)
            a=res['annual_detail']
            if not np.isfinite(a.accounting_residual.to_numpy()).all() or a.accounting_residual.abs().max()>1e-6:
                raise ArithmeticError('Annual asset and payout reconciliation failed')
            complete.append((name,res))
        progress.empty()
        st.session_state[store_key]=(signature,complete)
        st.success('Analysis complete. All cases passed the asset and payout reconciliation checks.')
    except Exception as e:
        st.error(f'Unable to complete analysis: {e}')
        st.stop()

# Saved reference data remain bundled for internal validation, without a dashboard control.

stored=st.session_state.get(store_key)
if stored is None or stored[0]!=signature:
    st.info('Choose assumptions and click Run analysis. The results are calculated only when requested; no illustrative figures are substituted.')
    if page=='Overview':
        placeholders=st.columns(4,gap='small')
        for c,props in zip(placeholders,[('ENDING REAL ENDOWMENT','▤','#2F7BC9','rgba(47,123,201,.12)'),
          ('UNPAID PAYOUT RISK','⬡','#C18D28','rgba(193,141,40,.14)'),
          ('MINIMUM LIQUIDITY BUFFER','◈','#13A28E','rgba(19,162,142,.13)'),
          ('EXPECTED SHORTFALL (95%)','▥','#7E69D1','rgba(126,105,209,.12)')]):
            with c: card(props[0],'—','Run analysis to calculate',*props[1:])
        with st.container(border=True):
            st.markdown('#### Real endowment — range of outcomes')
            st.markdown('<div class="model-chart-placeholder">Run analysis to display the five-year endowment distribution.</div>',unsafe_allow_html=True)
    render_bottom_panels()
    st.stop()

cases=stored[1]
focus=cases[0][1]
st.caption(f'{institution} institution · {profile_choice} profile · selected institutional cohort: {cohort_for_size(initial)} · {paths:,} matched paths per case · Five years, 2027–2031')
if page=='Overview':
    kpis(focus)
    a,b=st.columns([1.77,1],gap='medium',vertical_alignment='top')
    with a:
        with st.container(border=True):
            st.plotly_chart(wealth_chart(focus,initial),width='stretch')
    with b:
        st.markdown('<div class="model-read-guide"><div class="model-guide-title">ⓘ &nbsp; How to read these results</div>'
          '<div class="model-guide-entry"><div class="model-guide-body"><strong>Real endowment</strong> — Inflation-adjusted wealth including restricted gifts.</div></div>'
          '<div class="model-guide-entry"><div class="model-guide-body"><strong>Unpaid payout risk</strong> — Paths with at least one unfunded scheduled distribution.</div></div>'
          '<div class="model-guide-entry"><div class="model-guide-body"><strong>Liquidity buffer</strong> — Median path-minimum accessible liquidity relative to funding requirements.</div></div>'
          '<div class="model-guide-entry"><div class="model-guide-body"><strong>ES95</strong> — Average loss of terminal real principal in the worst 5% of paths.</div></div>'
          '</div>',unsafe_allow_html=True)
    y=focus['yearly'];m=focus['metrics']
    st.markdown('<div class="model-takeaway"><strong>Key takeaways</strong>'+''.join(
        '<p>• '+escape(v)+'</p>' for v in [f"Median real ending wealth: ${m['median_ending_real_m']:,.1f}M.",
          f"Unpaid payout risk: {m['unpaid_payout_probability_pct']:.1f}%.",
          f"Median path-minimum liquidity buffer: {m['median_min_liquidity_buffer_x']:.2f}×."]
        )+'</div>',unsafe_allow_html=True)
    st.markdown('### Why did the endowment change?')
    y=focus['yearly']
    left,right=st.columns([1.8,1],gap='medium',vertical_alignment='top')
    with left:
        with st.container(border=True):
            chart=go.Figure()
            for label,col,sign,color in [
                ('Investment gain','mean_investment_gain_m',1,'#20805F'),
                ('Restricted gifts','mean_gifts_m',1,'#3174D7'),
                ('Annual payout','mean_actual_payout_m',-1,'#E7A31A')]:
                values=sign*y[col].to_numpy(float)
                chart.add_trace(go.Bar(x=y.year,y=values,name=label,marker_color=color,
                    text=[f'{v:+,.2f}' for v in values],textposition='outside',
                    textfont=dict(size=10)))
            style_figure(chart,'Mean annual cash flows — dollars added and distributed ($M)',
                'Net annual cash flow ($M)',height=405)
            chart.update_layout(barmode='group',legend=dict(orientation='h',y=1.11,x=0),
                margin=dict(l=10,r=12,t=82,b=42))
            chart.update_xaxes(dtick=1)
            st.plotly_chart(chart,width='stretch')
            ending_row={'Measure':'Mean nominal endowment at year-end ($M)'}
            ending_row.update({str(int(r.year)):f'${r.mean_nominal_endowment_m:,.2f}' for _,r in y.iterrows()})
            st.dataframe(pd.DataFrame([ending_row]),hide_index=True,width='stretch')
            st.caption('Mean gains include rebalancing costs. Net asset-sale costs, if nonzero, are an additional negative component in the exact cash-flow reconciliation. Capital calls transfer cash to private holdings and are not wealth outflows.')
    with right:
        start_nominal=float(initial)
        end_nominal=float(y.mean_nominal_endowment_m.iloc[-1])
        last=y.iloc[-1]
        net_gain=(float(last.mean_investment_gain_m)+float(last.mean_gifts_m)
                  -float(last.mean_actual_payout_m)-float(last.mean_asset_sale_cost_m)
                  -float(last.mean_extra_support_paid_m))
        with st.container(border=True):
            st.markdown('**Wealth trajectory**')
            st.write(f'Mean nominal assets change from ${start_nominal:,.2f}M at the start to ${end_nominal:,.2f}M in 2031 ({end_nominal-start_nominal:+,.2f}M).')
        with st.container(border=True):
            st.markdown('**What drives the change?**')
            st.write(f'2031: ${last.mean_investment_gain_m:,.2f}M investment gains + '
                     f'${last.mean_gifts_m:,.2f}M restricted gifts − '
                     f'${last.mean_actual_payout_m:,.2f}M scheduled payouts − '
                     f'${last.mean_asset_sale_cost_m:,.2f}M asset-sale costs '
                     f'= {net_gain:+,.2f}M net change.')
        with st.container(border=True):
            st.markdown('**Liquidity and payout sustainability**')
            st.write(f"{m['unpaid_payout_probability_pct']:.2f}% probability of at least one unpaid planned payout; "
                     f"{m['median_min_liquidity_buffer_x']:.2f}× median path-minimum liquidity coverage.")
    with st.expander('Annual endowment and funding cash flows'):
        line_chart([('Planned payout',focus)],'mean_planned_payout_m','Scheduled payout','Payout ($M)',display_labels=True)
        st.dataframe(y[['year','mean_nominal_endowment_m','mean_investment_gain_m','mean_gifts_m','mean_actual_payout_m',
            'mean_support_gap_m','median_liquidity_buffer_x']].round(3),hide_index=True,width='stretch')

elif page=='Portfolio analysis':
    st.markdown('### Forward portfolio outcomes')
    if size_mode:
        sized=size_comparison(cases)
        st.dataframe(sized.round(2),hide_index=True,width='stretch')
        st.caption('The default comparison cases use different observed institutional profiles ($101M–$250M and $1B–$5B) as well as different size-appropriate investment strategies. Matching the profile percentile and market seed does not hold expense, tuition, gift or spending ratios constant. Normalized metrics enable comparison, NOT causal attribution to endowment size.')
        cohort_rows=[]
        for amt in (150.,3000.):
            i=institutional(replace(base,initial_m=amt,strategy=STRATEGIES[group(amt)][0]))
            cohort_rows.append({'Initial endowment':f'${amt:,.0f}M','Source cohort':cohort_for_size(amt),
                'Spending rate (%)':100*i['effective_spending_rate'],
                'Expenses / endowment (%)':100*i['expenses_to_endowment_ratio'],
                'Required support / expenses (%)':100*i['support_ratio'],
                'Tuition share of expenses (%)':100*i['tuition_share'],
                'Expense growth (%)':100*i['annual_expense_growth'],
                'New gift rate (%)':100*i['gift_rate']})
        st.markdown('#### Institutional assumption differences (source percentiles)')
        st.dataframe(pd.DataFrame(cohort_rows).round(2),hide_index=True,width='stretch')
        st.caption('Some size/type cohorts have fewer than 30 observed institutions for certain source parameters. Review the institutional sample-size reference file. These are representative observations, not statements for any named university.')
        a,b=st.columns(2)
        with a:
            line_chart(cases,'median_real_endowment_m','Total real endowment ($M) — size comparison','Real wealth ($M)')
        with b:
            line_chart(cases,'median_liquidity_buffer_x','Liquidity coverage — comparable multiples','Funding coverage (×)')
    else:
        st.dataframe(table_for(cases).round(2),hide_index=True,width='stretch')
        a,b=st.columns(2)
        with a:
            line_chart(cases,'median_real_endowment_m','Real endowment purchasing power','Real wealth ($M)')
            line_chart(cases,'median_liquidity_buffer_x','Liquidity after annual payout','Funding coverage (×)')
        with b:
            line_chart(cases,'median_real_eligible_m','Eligible assets for future payouts','Real eligible assets ($M)')
            line_chart(cases,'mean_actual_payout_m','Average payout delivered','Payout ($M)')
    st.markdown('### Simulated investment returns versus historical evidence')
    st.caption('Live simulation: median compounded five-year portfolio investment return across paths (2027–2031), not total endowment growth. Historical strategy: Sep 2011–Aug 2026 annualized net return. Observed institutional peers: fiscal window ending Jun 2025. Differences in percentage points are descriptive, **not calibration errors**.')
    validation=return_validation_table(cases,horizon=5)
    st.dataframe(validation.round(2),hide_index=True,width='stretch')
    st.download_button('Download return validation (CSV)',validation.to_csv(index=False),
        file_name=f'return_validation_{paths}_paths.csv',key='download_return_validation_v17')
    st.caption('Simulated P10–P90 shows scenario dispersion, not a confidence interval for the median. The institutional inputs do not set investment-return targets. Historical peer return bands cover BROADER Small/Large groups, not precisely the $101M–$250M/$1B–$5B institutional cohorts; do not treat these as exact cohort-return matches.')
    st.warning('Interpretation: the historical optimizer was not rerun each forward year; Optimized Annual uses August 2026 targets. The simulation bootstrap samples complete joint asset/CPI quarters since 2007, not the historical strategy backtest period. Differences in strategy rankings therefore require methodology review.')
    st.markdown('### Investment-return volatility cross-check')
    st.caption('Forward volatility uses annual portfolio investment returns pooled across simulated paths and years (asset history 2007–2026). Historical risk annualizes monthly backtested strategy net returns from Sep 2011–Aug 2026. These different windows and frequencies make this a diagnostic, NOT a like-for-like calibration test. Actual institutional peer volatility is not available in the supplied peer table.')
    st.dataframe(simulation_historical_risk_check(cases).round(2),hide_index=True,width='stretch')
    st.markdown('### Historical endowment reality check')
    st.caption('The following peer ranges and strategy returns use the same historical fiscal-year window ending June 2025. They MUST NOT be compared directly with simulated 2027–2031 returns as if dates or methods were identical.')
    if size_mode:
        benchmark_groups=['Small','Large']
    else: benchmark_groups=[size_group]
    for sz in benchmark_groups:
        peer=peer_comparison(sz,horizon)
        st.markdown(f'**{sz} endowment peers · {horizon}-year historical window ending June 2025**')
        display=peer[['Strategy','Strategy return','Peer P25','Peer median','Peer P75','Percentile in peers','Institution count']].copy()
        for c in ('Strategy return','Peer P25','Peer median','Peer P75','Percentile in peers'):
            display[c]=(100*display[c]).round(2)
        st.dataframe(display.rename(columns={c:c+' (%)' for c in ['Strategy return','Peer P25','Peer median','Peer P75','Percentile in peers']}),hide_index=True,width='stretch')
        if not peer.empty:
            selected=peer.copy()
            fig=go.Figure()
            fig.add_trace(go.Bar(x=selected.Strategy,y=100*selected['Strategy return'],
                text=[f'{v:.2f}' for v in 100*selected['Strategy return']],textposition='outside',
                name='Strategy backtest',marker_color=PALETTE['accent']))
            fig.add_hline(y=100*selected['Peer median'].iloc[0],line=dict(color=PALETTE['teal'],dash='dash'),
                annotation_text='Actual peer median',annotation_position='top left')
            style_figure(fig,f'{sz}: portfolio versus historical peer median','Annualized return (%)',height=350)
            st.plotly_chart(fig,width='stretch')
    st.markdown('### Historical portfolio return and risk (Sep 2011–Aug 2026)')
    for sz in benchmark_groups:
        st.caption(f'{sz} portfolio history, net of routine trading costs but excluding management fees')
        st.dataframe(historical_risk(sz).drop(columns=['Strategy_ID']).round(2),hide_index=True,width='stretch')
    st.markdown('### Asset allocation and liquidity drivers')
    for sz in benchmark_groups:
        st.caption(f'{sz} portfolios · August 2026 starting allocations')
        exposure=portfolio_exposures(sz)
        st.dataframe(exposure.drop(columns=['Strategy_ID','Endowment size']).round(2),hide_index=True,width='stretch')
    with st.expander('Why return and payout outcomes differ',expanded=False):
        st.dataframe(diagnostic_table(cases).round(2),hide_index=True,width='stretch')
        st.info('The results separate realized capital calls, asset-sale costs and unpaid payouts. Private allocations and qualifying liquid shares are shown above. Portfolio value and payout availability are not the same measure.')

elif page=='Payout risk':
    m=focus['metrics'];a=focus['annual_detail']; y=focus['yearly']
    st.markdown('### Four core measures')
    cc=st.columns(4)
    for c,args in zip(cc,[
        ('UNPAID PAYOUT RISK',f"{m['unpaid_payout_probability_pct']:.1f}%",'Any missed scheduled distribution','⬡','#C18D28','rgba(193,141,40,.14)'),
        ('MINIMUM LIQUIDITY BUFFER',f"{m['median_min_liquidity_buffer_x']:.2f}×",'Median minimum across the 5 years','◈','#13A28E','rgba(19,162,142,.13)'),
        ('REAL ELIGIBLE PRINCIPAL EROSION',f"{m['eligible_erosion_probability_pct']:.1f}%",'Real eligible wealth below starting principal at least once','▤','#2F7BC9','rgba(47,123,201,.12)'),
        ('EXPECTED SHORTFALL (95%)',f"{m['purchasing_power_es95_pct']:.1f}%",'Real purchasing-power loss in the worst 5% of paths','▥','#7E69D1','rgba(126,105,209,.12)'),
    ]):
        with c:card(*args)
    if m['unpaid_payout_probability_pct']==0:
        miss_upper=100*(1-0.05**(1/max(1,focus['options'].paths)))
        st.caption(f'No missed scheduled payouts were observed in {focus["options"].paths:,} paths. An approximate one-sided 95% binomial upper bound is {miss_upper:.2f}% for the event probability; an observed 0% does not prove zero real-world risk.')
    a1,b1=st.columns(2)
    with a1:
        planned_fig=go.Figure()
        planned_fig.add_trace(go.Scatter(x=y.year,y=y.mean_planned_payout_m,
            mode='lines+markers+text',text=[f'{v:,.2f}' for v in y.mean_planned_payout_m],
            textposition='bottom center',name='Scheduled payout',
            line=dict(color=PALETTE['accent'],dash='dot',width=3)))
        planned_fig.add_trace(go.Scatter(x=y.year,y=y.mean_actual_payout_m,
            mode='lines+markers+text',text=[f'{v:,.2f}' for v in y.mean_actual_payout_m],
            textposition='top center',name='Delivered payout',
            line=dict(color=PALETTE['teal'],width=3)))
        style_figure(planned_fig,'Planned versus delivered annual payout','Payout ($M)',height=350)
        st.plotly_chart(planned_fig,width='stretch')
        st.caption('The dotted line is scheduled spending; the solid line is actual funded spending. Differences are calculated path by path.')
    with b1:
        line_chart([('Liquidity',focus)],'median_liquidity_buffer_x','Post-payout liquidity buffer','Funding coverage (×)',display_labels=True)
    st.dataframe(y[['year','mean_planned_payout_m','mean_actual_payout_m','mean_unpaid_payout_m',
        'mean_support_gap_m','median_liquidity_buffer_x','median_real_endowment_m','median_real_eligible_m']].round(3),
        hide_index=True,width='stretch')
    st.info('A support gap is NOT an unpaid scheduled payout. Eligible-asset erosion measures real wealth, not immediately saleable cash. Restricted gifts increase total wealth but cannot pay current distributions.')
    with st.expander('Additional downside and cash-flow diagnostics',expanded=False):
        cc=st.columns(3)
        cc[0].metric('Purchasing-power ES95',f"{m['purchasing_power_es95_pct']:.1f}%")
        cc[1].metric('Total real principal erosion',f"{m['total_erosion_probability_pct']:.1f}%")
        pos=a[a.institutional_support_gap>1e-9]
        cc[2].metric('Mean positive support gap (secondary)',f"${pos.institutional_support_gap.mean() if len(pos) else 0:.2f}M")
        st.dataframe(diagnostic_table([('Selected strategy',focus)]).round(2),hide_index=True,width='stretch')
        st.caption('ES95 is the mean terminal purchasing-power loss in the worst 5% of simulations, relative to starting wealth; it does not measure annual payout failure.')

elif page=='Stress testing & policies':
    st.markdown('### Stress scenario and management response')
    st.dataframe(table_for(cases).round(2),hide_index=True,width='stretch')
    if stress=='10% enrollment decline':
        st.markdown('#### Enrollment funding need — separate from scheduled payouts')
        gap_rows=[]
        for name,result in cases:
            y=result['yearly']
            for _,rr in y.iterrows():
                gap_rows.append({'Case':name,'Year':int(rr.year),
                     'Tuition revenue lost ($M)':rr.mean_tuition_loss_m,
                     'Expense growth avoided ($M)':rr.mean_avoided_expense_growth_m,
                     'Net additional funding need ($M)':rr.mean_enrollment_gap_m,
                     'Additional endowment support paid ($M)':rr.mean_extra_support_paid_m,
                     'Unfunded enrollment need ($M)':rr.mean_unfunded_enrollment_gap_m})
        st.dataframe(pd.DataFrame(gap_rows).round(2),hide_index=True,width='stretch')
        st.caption('Operating-budget figures are diagnostics for enrollment stress only. The planned endowment payout remains determined by its own spending rule, and any extra distribution is an explicitly selected policy response.')
    if stress_mode.startswith('Compare $150M'):
        st.markdown('#### Two-cohort stress comparison — normalized outcomes')
        st.dataframe(size_comparison(cases).round(2),hide_index=True,width='stretch')
        st.caption('Each case uses its own observed institutional cohort assumptions. Outcomes are normalized by initial endowment for comparability; no causal size-only interpretation is intended.')
        rows=[]
        for sz in ('Small','Large'):
            sub=[(name,r) for name,r in cases if name.startswith(sz+' (')]
            if not sub: continue
            start=sub[0][1]['metrics']; amount=sub[0][1]['options'].initial_m
            for name,res in sub[1:]:
                m=res['metrics']
                rows.append({'Cohort':sz,'Comparison case':name.split(' · ')[-1],
                   'Change in payout-failure risk (pp)':m['unpaid_payout_probability_pct']-start['unpaid_payout_probability_pct'],
                   'Change in support-gap risk (pp)':m['support_gap_probability_pct']-start['support_gap_probability_pct'],
                   'Change in ending real wealth / initial (pp)':100*(m['median_ending_real_m']-start['median_ending_real_m'])/amount,
                   'Change in liquidity buffer (×)':m['median_min_liquidity_buffer_x']-start['median_min_liquidity_buffer_x']})
        st.markdown('#### Impact relative to each cohort baseline')
        st.dataframe(pd.DataFrame(rows).round(2),hide_index=True,width='stretch')
    elif stress_mode.startswith('Compare all'):
        deltas=strategy_stress_deltas(cases)
        st.markdown('#### Change from baseline under the selected stress')
        st.dataframe(deltas.round(2),hide_index=True,width='stretch')
        baseline_cases=[(name.split(' · ')[0],r) for name,r in cases if name.endswith(' · Baseline')]
        stress_cases=[(name.split(' · ')[0],r) for name,r in cases if name.endswith(' · Stress response')]
        ranked_base=preferred_strategy(baseline_cases,objective)
        ranked_stress=preferred_strategy(stress_cases,objective)
        l,r=st.columns(2)
        with l:
            st.markdown('**Baseline strategy ranking**')
            st.dataframe(ranked_base.round(2),hide_index=True,width='stretch')
        with r:
            st.markdown('**Stress strategy ranking**')
            st.dataframe(ranked_stress.round(2),hide_index=True,width='stretch')
        if not ranked_base.empty and not ranked_stress.empty:
            initial_choice=ranked_base.iloc[0].Strategy; stress_choice=ranked_stress.iloc[0].Strategy
            message=('The preferred portfolio changes under this stress.' if initial_choice!=stress_choice else 'The preferred portfolio remains the same under this stress.')
            st.info(f'**{message}** Baseline: {initial_choice}; stress: {stress_choice}. Ranking follows the explicitly selected objective and is not an investment recommendation.')
    else:
        st.markdown('#### Baseline versus stress and policy')
        diffs=[]; bm=cases[0][1]['metrics']
        for name,r in cases[1:]:
            m=r['metrics']
            diffs.append({'Case':name,'Change in unpaid payout risk (pp)':m['unpaid_payout_probability_pct']-bm['unpaid_payout_probability_pct'],
                          'Change in real ending wealth / initial (pp)':100*(m['median_ending_real_m']-bm['median_ending_real_m'])/initial,
                          'Change in liquidity buffer (×)':m['median_min_liquidity_buffer_x']-bm['median_min_liquidity_buffer_x'],
                          'Change in ES95 (pp)':m['purchasing_power_es95_pct']-bm['purchasing_power_es95_pct']})
        st.dataframe(pd.DataFrame(diffs).round(2),hide_index=True,width='stretch')
    if stress_mode.startswith('Compare $150M'):
        # Never juxtapose $150M and $3B as unnormalized dollar wealth charts.
        for column,title,ylabel in [
            ('median_real_endowment_m','Real wealth / initial wealth','Percent of starting endowment (%)'),
            ('mean_support_gap_m','Annual operating-support gap / initial','Percent of starting endowment (%)'),
            ('mean_actual_payout_m','Annual payout delivered / initial','Percent of starting endowment (%)'),
        ]:
            fig=go.Figure()
            for name,r in cases:
                year=r['yearly']; amount=r['options'].initial_m
                val=100*year[column]/amount
                fig.add_trace(go.Scatter(x=year.year,y=val,
                    mode='lines+markers+text',text=[f'{v:,.2f}' for v in val],
                    textposition='top center',name=name))
            style_figure(fig,title,ylabel,height=340)
            st.plotly_chart(fig,width='stretch')
        line_chart(cases,'median_liquidity_buffer_x','Liquidity coverage under stress','Funding coverage (×)')
    else:
        a1,b1=st.columns(2)
        with a1:
            line_chart(cases,'median_real_endowment_m','Real wealth under stress','Real wealth ($M)')
            line_chart(cases,'mean_support_gap_m','Operating-support gap under stress','Support gap ($M)')
        with b1:
            line_chart(cases,'median_liquidity_buffer_x','Available liquidity after payout','Coverage (×)')
            line_chart(cases,'mean_actual_payout_m','Payouts delivered during stress','Payout ($M)')
    with st.expander('Funding and market-return drivers',expanded=False):
        st.dataframe(diagnostic_table(cases).round(2),hide_index=True,width='stretch')
        st.info('Institutional benchmark stress: tuition losses less avoided expense growth create an enrollment funding gap; they do not automatically increase the scheduled endowment payout. Optional extra withdrawals require the explicit support policy and are capped by the 5% spending collar plus liquidity. Public one-year stress uses full-year tuition loss; this timing choice should be confirmed with the institutional team.')

# Export current calculations and settings; CSV rows are the original model outputs.
st.markdown('#### Download results')
summary=table_for(cases)
l,r=st.columns(2)
with l:
    st.download_button('Download comparison CSV',summary.to_csv(index=False),file_name='endowment_comparison.csv')
with r:
    st.download_button('Download model settings',json.dumps([asdict(c['options']) for _,c in cases],indent=2),file_name='run_settings.json')
if st.button('Prepare complete calculation archive'):
    st.session_state['full_export_v16']=all_exports(cases,summary)
if 'full_export_v16' in st.session_state:
    st.download_button('Download all calculations (ZIP)',st.session_state['full_export_v16'],file_name='endowment_all_calculations.zip')

# Keep methodology and applied settings available as collapsed panels at the end.
render_bottom_panels()
