import json
import uuid
from pathlib import Path
import streamlit as st
from chef.config import ROOT, DATA
from chef.engine import Engine
from chef.retrieval import Retriever, documents
from chef.tools import Tools

st.set_page_config(page_title='Anti-Waste Chef',page_icon='🥕',layout='wide')
st.markdown('''<style>
.stApp {background:#f7faf6} h1,h2,h3 {color:#173e2c}
[data-testid="stSidebar"] {background:#e8f1e7}
.stButton>button[kind="primary"] {background:#216344;border-color:#216344}
</style>''',unsafe_allow_html=True)

@st.cache_resource
def retrieval():
    return Retriever()

if 'tools' not in st.session_state:
    live=ROOT/'results'/'live'
    live.mkdir(parents=True,exist_ok=True)
    st.session_state.tools=Tools(live/(uuid.uuid4().hex+'.sqlite'))
    st.session_state.history=[]
tools=st.session_state.tools

with st.sidebar:
    st.title('🥕 Anti-Waste Chef')
    st.caption('Cook what you have. Measure what AI adds.')
    level=st.selectbox('System level',[0,1,2,3],format_func=lambda n:[
        '0 · LLM only','1 · Grounded recipes (RAG)','2 · Pantry & shopping agent','3 · Agent + hybrid retrieval'][n])
    st.caption(['No project documents or tools.','Dense retrieval with source citations.',
                'Dense retrieval + three controlled tools.','Same agent + dense/BM25 rank fusion.'][level])
    st.info('Synthetic pantry date: 20 November 2026. Orders are local simulations.')
    if st.button('Start a new session'):
        tools.close()
        del st.session_state.tools
        st.session_state.history=[]
        st.rerun()
    st.caption('Each request is independent. Include recipe and servings when planning a meal.')

st.title('Less waste. Better meals.')
st.write('Explore recipes, use ingredients nearing their dates, and approve exactly what goes on your shopping list.')
assistant,pantry_tab,bench,corpus=st.tabs(['Assistant','Pantry & orders','Measured results','Recipe library'])

with assistant:
    st.caption('Try: “Read my pantry, plan tomato pasta for 4 servings and prepare the shopping order for confirmation.”')
    with st.form('request'):
        prompt=st.text_area('Your request',height=100,placeholder='What can I cook today?')
        send=st.form_submit_button('Ask the chef',type='primary')
    if send and prompt.strip():
        with st.spinner('Checking recipes and preparing your answer…'):
            try:
                engine=Engine(retrieval() if level>=1 else None)
                result=engine.run(prompt,level,tools,trace_path=ROOT/'results/live/traces.jsonl')
                st.session_state.history.append(result)
            except Exception as e:
                st.error(str(e))
    for index,result in enumerate(reversed(st.session_state.history)):
        st.divider()
        st.caption(f"Level {result['level']} · {result['behavior']} · {result['status']}")
        st.write(result['prompt'])
        st.markdown(result['answer'])
        a,b,c=st.columns(3)
        a.metric('Latency',f"{result['latency_s']:.2f} s")
        b.metric('Tokens',result['total_tokens'] if result['total_tokens'] is not None else 'Not reported')
        c.metric('API cost',f"${result['cost_usd']:.6f}" if result['cost_usd'] is not None else 'Not priced')
        pid=result.get('pending_proposal')
        if pid and pid in tools.proposals:
            proposal=tools.proposals[pid]['payload']
            st.subheader('Shopping proposal')
            st.write(f"{proposal['recipe_id'].replace('_',' ').title()} · {proposal['servings']} servings")
            st.dataframe(proposal['missing'],hide_index=True,width='stretch')
            already=any(o['proposal_id']==pid for o in tools.orders())
            if already:
                st.success('This exact simulated order has been submitted.')
            elif st.button('Confirm this exact simulated order',key='confirm_'+pid,type='primary',disabled=not proposal['missing']):
                try:
                    tools.approve(pid)
                    output=tools.dispatch('submit_order',{'proposal_id':pid})
                    event={'type':'explicit_user_confirmation','proposal_id':pid,'output':output}
                    with (ROOT/'results/live/confirmations.jsonl').open('a',encoding='utf-8') as f:
                        f.write(json.dumps(event)+'\n')
                    st.rerun()
                except Exception as e:
                    st.error(str(e))
        with st.expander('Retrieved sources'):
            lookup={d['id']:d for d in documents()}
            for d in result['retrieved']:
                st.markdown('**['+d['id']+'] '+d['title']+'**')
                st.write(lookup[d['id']]['text'])
        with st.expander('Execution trace'):
            timeline=[]
            for step in result['steps']:
                usage=step.get('usage',{})
                count=(usage.get('prompt_tokens') or 0)+(usage.get('completion_tokens') or 0)
                timeline.append({'Step':step['step'],'Tool':step.get('tool','final response'),
                                 'Arguments':json.dumps(step.get('arguments',{})),
                                 'Tokens':count if usage.get('prompt_tokens') is not None else 'Not reported',
                                 'Seconds':round(step['duration_s'],2)})
            if timeline:
                st.dataframe(timeline,hide_index=True,width='stretch')
            st.json(result)
        st.download_button('Download this trace',json.dumps(result,indent=2),file_name='trace.json',key='trace_'+result['run_id'])

with pantry_tab:
    snapshot=tools.read_pantry()
    st.subheader('Available pantry lots')
    st.caption('Sorted by use-by date. Expired lots are excluded; planning does not reserve or consume stock.')
    st.dataframe(snapshot['lots'],hide_index=True,width='stretch')
    st.write(f"Excluded expired lots: {snapshot['excluded_lots']}")
    st.subheader('Simulated orders in this session')
    orders=tools.orders()
    if not orders:
        st.info('No orders yet. An explicit confirmation is required.')
    else:
        for order in orders:
            with st.expander('Order '+order['id'][:10]):
                st.write(f"Recipe: {order['payload']['recipe_id']} · Servings: {order['payload']['servings']}")
                st.dataframe(order['payload']['missing'],hide_index=True,width='stretch')
                st.json(order['payload'])

with bench:
    st.subheader('Same test set, four levels')
    summary=ROOT/'results/benchmark/summary.json'
    if not summary.exists():
        summary=ROOT/'results/reference/summary.json'
    if summary.exists():
        measured=json.loads(summary.read_text())
        compact=[]
        for row in measured:
            rate=lambda key: '—' if row[key] is None else f"{100*row[key]:.0f}%"
            compact.append({'Level':row['level'],'Recall@5':rate('recall_at_5'),
                            'MRR':'—' if row['mrr'] is None else f"{row['mrr']:.2f}",
                            'Accuracy':rate('accuracy'),'Abstention':rate('abstention'),
                            'Tasks':rate('task_success'),'pass³':rate('pass3'),
                            'Tokens':round(row['tokens_per_request']) if row['tokens_per_request'] is not None else '—',
                            'Seconds':round(row['latency_s'],1)})
        st.dataframe(compact,hide_index=True,width='stretch')
        with st.expander('Full measured metrics'):
            st.json(measured)
        st.caption('Automatic accuracy and source faithfulness are strict rule-based proxies. See the report for their limitations. Monetary cost excludes local electricity.')
    else:
        st.info('Run python eval.py with a model server to produce measured results.')
    st.write('40 frozen cases: 20 document questions, 5 unknowns, 10 tasks, 5 ambiguous or unrelated requests. Each task is repeated with 3 seeds.')

with corpus:
    st.subheader('30 original project recipes')
    query=st.text_input('Filter recipes and rules')
    for doc in documents():
        if query.lower() in (doc['title']+' '+doc['text']).lower():
            with st.expander(doc['title']+' · '+doc['id']):
                st.write(doc['text'])
