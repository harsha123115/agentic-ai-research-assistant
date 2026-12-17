import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator
from backend.workflow import run_research

app = FastAPI(title='Agentic AI Research Assistant', version='1.0.0')

class ResearchRequest(BaseModel):
    query: str = Field(min_length=5, max_length=1000)
    @field_validator('query')
    @classmethod
    def clean(cls, value):
        value = value.strip()
        if len(value) < 5:
            raise ValueError('Enter at least five characters.')
        return value

@app.get('/api/health')
def health():
    return {'status': 'ok'}

@app.post('/api/research')
def research(request: ResearchRequest):
    try:
        return run_research(request.query)
    except RuntimeError as exc:
        if str(exc).startswith('Set GOOGLE_API_KEY'):
            raise HTTPException(503, str(exc)) from exc
        logging.exception('Research failed')
        raise HTTPException(502, 'Research failed; check backend logs and API configuration.') from exc
    except Exception as exc:
        logging.exception('Research failed')
        raise HTTPException(502, 'Research failed; check backend logs and API configuration.') from exc
