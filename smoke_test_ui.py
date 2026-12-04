"""Headless four-section Streamlit checks, including collapsed-by-default panels."""
import runpy,sys,types,traceback
from pathlib import Path
ROOT=Path(__file__).parent if (Path(__file__).parent/'app.py').exists() else Path(__file__).parent/'Final_v5'
sys.path.insert(0,str(ROOT))

class Stopped(Exception): pass
class Context:
    def __enter__(self): return self
    def __exit__(self,*args): return False
    def progress(self,*args,**kwargs):return self
    def empty(self,*args,**kwargs):return None
    def metric(self,*args,**kwargs):return None

for target in ('Overview','Portfolio analysis','Payout risk','Stress testing & policies'):
    for click in (False,True):
        m=types.ModuleType('streamlit')
        state={'appearance':'Light'}
        m.session_state=state
        m.sidebar=Context()
        events=[]
        def generic(*args,**kwargs): return None
        def markdown(content,*args,**kwargs):
            events.append(str(content)[:100])
        def expander(label,*args,**kwargs):
            events.append('expander:'+str(label)+':'+str(kwargs.get('expanded')))
            return Context()
        def columns(n,*args,**kwargs):
            return [Context() for _ in range(n if isinstance(n,int) else len(n))]
        def selectbox(label,opts,*args,**kwargs):
            return opts[kwargs.get('index',0)]
        def multiselect(label,opts,*args,**kwargs):
            return kwargs.get('default',list(opts)[:3])
        def radio(label,opts,*args,**kwargs):
            return target if label=='Navigation' else opts[0]
        def number_input(label,*args,**kwargs):
            return kwargs.get('value',args[2] if len(args)>=3 else args[1] if len(args)>=2 else 0)
        def slider(label,*args,**kwargs):
            return kwargs.get('value',args[2] if len(args)>=3 else 0)
        def checkbox(label,*args,**kwargs):
            return kwargs.get('value',False)
        def button(label,*args,**kwargs):
            return bool(click and kwargs.get('key')=='run_v16')
        def cache_data(*args,**kwargs):
            def inner(func): return func
            if args and callable(args[0]):return args[0]
            return inner
        def stop():raise Stopped()
        funcs=dict(set_page_config=generic,markdown=markdown,radio=radio,columns=columns,
            container=lambda *a,**k:Context(),expander=expander,selectbox=selectbox,number_input=number_input,
            slider=slider,checkbox=checkbox,multiselect=multiselect,
            select_slider=lambda *a,**k:k['value'] if 'value' in k else k['options'][0],
            button=button,cache_data=cache_data,
            progress=lambda *a,**k:Context(),stop=stop,
            dataframe=generic,plotly_chart=generic,download_button=generic,
            divider=generic,caption=generic,info=generic,success=generic,error=generic,
            warning=generic,write=generic)
        for name,obj in funcs.items(): setattr(m,name,obj)
        sys.modules['streamlit']=m
        try:
            runpy.run_path(str(ROOT/'app.py'),run_name=f'__smoke_{target.replace(" ","_")}_{click}__')
        except Stopped:
            pass
        except Exception:
            print('FAILED',target,'clicked',click)
            traceback.print_exc()
            raise
        if target=='Overview':
            assert any('Review and edit additional assumptions' in e for e in events),events
            assert any('Model guide' in e for e in events),events
        assert any('Review applied settings before running' in e for e in events),target
        assert all(not ev.endswith(':True') for ev in events if ev.startswith('expander:Review')),target
        assert not any('View precomputed 5,000-path reference results' in e for e in events)
        print('OK',target,'clicked',click,'rendered sections',len(events))
