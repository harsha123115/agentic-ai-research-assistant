import os
from dotenv import load_dotenv
from langgraph.graph import StateGraph, START, END
from langchain_google_genai import ChatGoogleGenerativeAI
from ddgs import DDGS
from backend.core import State, make_nodes

load_dotenv()

def web_search(query):
    return list(DDGS(timeout=15).text(query, max_results=5))

def build_graph(model, search=web_search):
    plan, research, report = make_nodes(model, search)
    graph = StateGraph(State)
    graph.add_node('plan', plan)
    graph.add_node('research', research)
    graph.add_node('report', report)
    graph.add_edge(START, 'plan')
    graph.add_edge('plan', 'research')
    graph.add_edge('research', 'report')
    graph.add_edge('report', END)
    return graph.compile()

def run_research(query):
    key = os.getenv('GOOGLE_API_KEY')
    if not key:
        raise RuntimeError('Set GOOGLE_API_KEY in .env before running research.')
    model = ChatGoogleGenerativeAI(model=os.getenv('GEMINI_MODEL', 'gemini-2.5-flash'), google_api_key=key, temperature=0.2, max_retries=1)
    return build_graph(model).invoke({'query': query})
