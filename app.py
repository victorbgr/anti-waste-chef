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
        '0 · LLM only','1 · Grounded recipes (RAG)','2 · Pantry & shopping agent','3 · Adaptive planner'][n])
    st.caption(['No project documents or tools.','Dense retrieval with source citations.',
                'Dense retrieval + controlled pantry, recommendation and shopping tools.','Dependency plans, independent read waves and bounded repair after observed errors.'][level])
    st.info('Synthetic pantry date: 20 November 2026. Orders are local simulations.')
    if st.button('Start a new session'):
        tools.close()
        del st.session_state.tools
        st.session_state.history=[]
        st.rerun()
    st.caption('Each request is independent. Include recipe and servings for shopping; include servings for a pantry recommendation.')

st.title('Less waste. Better meals.')
st.write('Explore recipes, use ingredients nearing their dates, and approve exactly what goes on your shopping list.')
assistant,pantry_tab,bench,corpus=st.tabs(['Assistant','Pantry & orders','Measured results','Recipe library'])

with assistant:
    st.caption('Try: “Read my pantry, plan tomato pasta for 4 servings and prepare the shopping order for confirmation.”')
    with st.form('request'):
        prompt=st.text_area('Your request',height=100,placeholder='Suggest a recipe for 2 servings to use up my pantry.')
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
        if result.get('policy_applied'):
            st.caption('Handled by the documented scope/intent policy. No model or tool call was needed.')
        plans=[step['plan'] for step in result['steps'] if 'plan' in step]
        if plans:
            with st.expander('Execution plan'):
                st.json(plans[-1])
                if result.get('workflow'):
                    st.write('Execution waves (independent reads may run together):')
                    st.json(result['workflow']['waves'])
                    st.caption(f"Repair attempts: {result['workflow']['replans']}. At most 2 repairs, 12 actions and 2 parallel workers.")
        a,b,c=st.columns(3)
        a.metric('Latency',f"{result['latency_s']:.2f} s")
        b.metric('Tokens',result['total_tokens'] if result['total_tokens'] is not None else 'Not reported')
        c.metric('API cost',f"${result['cost_usd']:.6f}" if result['cost_usd'] is not None else 'Not priced')
        pid=result.get('pending_proposal')
        if pid and result['behavior']=='confirmation' and pid in tools.proposals:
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
            for d in result.get('observed_sources',result['retrieved']):
                st.markdown('**['+d['id']+'] '+d['title']+'**')
                st.write(lookup[d['id']]['text'])
        tool_sources={c['source_id'] for c in result.get('recommendations',{}).get('candidates',[])}
        tool_sources.update(c['source_id'] for c in result.get('comparison',{}).get('candidates',[]))
        if pid and pid in tools.proposals:
            tool_sources.add('recipe:'+tools.proposals[pid]['payload']['recipe_id'])
        if tool_sources:
            with st.expander('Recipe references from tools'):
                st.caption('These recipes were used by the calculator or recommender; they are not added to the retrieval score.')
                for sid in sorted(tool_sources):
                    st.markdown('**['+sid+'] '+lookup[sid]['title']+'**')
                    st.write(lookup[sid]['text'])
        with st.expander('Execution trace'):
            timeline=[]
            for step in result['steps']:
                usage=step.get('usage',{})
                count=(usage.get('prompt_tokens') or 0)+(usage.get('completion_tokens') or 0)
                timeline.append({'Step':step['step'],'Stage':step.get('phase','react'),
                                 'Tool':step.get('tool','LLM plan' if step.get('phase') in ('plan','adaptive_plan') else 'final response'),
                                 'Arguments':json.dumps(step.get('arguments',{})),
                                 'Tokens':0 if step.get('phase') in ('execute_plan','dag_execute') else count if usage.get('prompt_tokens') is not None else 'Not reported',
                                 'Model seconds':round(step['duration_s'],2),
                                 'Tool seconds':round(step.get('tool_duration_s',0),3)})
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
        st.caption('Accuracy uses relation/negation rules. Exact-span verification and an independent learned semantic audit are reported separately. Neither substitutes for human review. See the provenance manifest: archived baseline runs retain their original generation version.')
        st.write('Recommendation success over 12 trials (4 scenarios × 3 seeds): '+', '.join(f"level {r['level']}: {100*r['recommendation_success']:.0f}%" for r in measured if r.get('recommendation_success') is not None))
    else:
        st.info('Run python eval.py with a model server to produce measured results.')
    st.write('40 core cases (20 document questions, 5 unknowns, 10 tasks, 5 ambiguous/off-topic), plus 8 separate supplemental cases. Tasks and 4 pantry recommendation scenarios run with 3 seeds. Main table uses core cases only.')
    for label,filename in [('Fresh sequential/adaptive comparison','results/adaptive_challenge/summary.json'),('Independent semantic audit','results/semantic/reference_audit.json')]:
        path=ROOT/filename
        if path.exists():
            with st.expander(label):
                data=json.loads(path.read_text())
                st.json(data.get('summary',data) if isinstance(data,dict) else data)
    st.caption('Semantic reference labels were drafted with AI assistance; human validation remains pending. Model calibration: 20 examples; disjoint validation: 20 examples.')

with corpus:
    st.subheader('30 original project recipes')
    query=st.text_input('Filter recipes and rules')
    for doc in documents():
        if query.lower() in (doc['title']+' '+doc['text']).lower():
            with st.expander(doc['title']+' · '+doc['id']):
                st.write(doc['text'])
