"""HTTP API. Run with: uvicorn jdmatch.api:app --reload"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from jdmatch import __version__
from jdmatch.llm import get_llm
from jdmatch.matcher import MatchResult, match

app = FastAPI(title="Resume JD Matcher", version=__version__)

MAX_CHARS = 50_000


class MatchRequest(BaseModel):
    resume_text: str = Field(min_length=1, max_length=MAX_CHARS)
    jd_text: str = Field(min_length=1, max_length=MAX_CHARS)
    use_llm: bool = True


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}


@app.post("/match", response_model=MatchResult)
def match_endpoint(req: MatchRequest) -> MatchResult:
    try:
        return match(req.resume_text, req.jd_text, llm=get_llm() if req.use_llm else None)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
