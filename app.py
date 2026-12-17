import os
import requests
import streamlit as st
from dotenv import load_dotenv
load_dotenv()
BASE = os.getenv('BACKEND_URL', 'http://127.0.0.1:8000').rstrip('/')
st.set_page_config(page_title='Research Assistant', page_icon='🔎', layout='wide')
st.title('Agentic AI Research Assistant')
st.caption('Gemini · LangGraph · Web evidence · FastAPI')
st.sidebar.markdown('### Workflow\n1. Plan research queries\n2. Search the web\n3. Synthesize a cited report')
st.sidebar.info('Search snippets are evidence, not verified full articles. Do not submit confidential information.')
with st.form('research'):
    query = st.text_area('Research topic', placeholder='Compare RAG and fine-tuning for enterprise assistants', max_chars=1000)
    submitted = st.form_submit_button('Start research', type='primary')
if submitted:
    st.session_state.pop('result', None)
    if len(query.strip()) < 5:
        st.warning('Enter at least five characters.')
    else:
        try:
            with st.spinner('Planning, searching and writing your report…'):
                response = requests.post(BASE + '/api/research', json={'query': query}, timeout=240)
                response.raise_for_status()
                st.session_state.result = response.json()
        except requests.RequestException as exc:
            st.error(f'Research failed: {exc}. Check the backend terminal and API key.')
if 'result' in st.session_state:
    data = st.session_state.result
    st.subheader('Research report')
    st.markdown(data['report'])
    for warning in data.get('warnings', []):
        st.warning(warning)
    with st.expander('Research plan'):
        for task in data.get('tasks', []): st.write(task)
    st.subheader('Retrieved sources')
    for source in data.get('sources', []):
        st.write(f"[{source['id']}] {source['title']}")
        st.link_button('Open source', source['url'])
        st.caption(source['snippet'])
    bibliography = '\n'.join(f"[{s['id']}] {s['title']} — {s['url']}" for s in data.get('sources', []))
    st.download_button('Download report', data['report'] + '\n\nSources\n' + bibliography, 'research-report.md', 'text/markdown')
