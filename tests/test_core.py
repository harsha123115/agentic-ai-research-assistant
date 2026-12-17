from types import SimpleNamespace
from backend.core import normalize_sources, make_nodes

class FakeModel:
    def invoke(self, prompt):
        return SimpleNamespace(content='query one\nquery two\nquery three' if prompt.startswith('Create') else 'Finding [1]')

def test_sources():
    rows = [{'href':'https://example.com','body':'Evidence'}, {'href':'https://example.com'}, {'href':'javascript:bad'}]
    assert len(normalize_sources(rows)) == 1

def test_workflow_nodes():
    plan, research, report = make_nodes(FakeModel(), lambda q: [{'href':'https://example.com','body':'Evidence'}])
    state = {'query':'Example topic'}
    state.update(plan(state)); state.update(research(state)); state.update(report(state))
    assert len(state['tasks']) == 3
    assert state['sources'][0]['id'] == 1
    assert state['report'] == 'Finding [1]'

def test_empty_search():
    _, research, report = make_nodes(FakeModel(), lambda q: [])
    state = research({'tasks':['topic']})
    assert 'No web evidence' in report(state)['report']

def test_search_failure():
    def fail(q): raise TimeoutError()
    _, research, _ = make_nodes(FakeModel(), fail)
    assert research({'tasks':['topic']})['warnings']
