"""Core matching logic.

The score is deterministic so it is explainable and testable:

    score = 70% skill coverage + 30% keyword coverage

* Skill coverage: share of the job's required skills (from the skill vocabulary) found in
  the resume.
* Keyword coverage: share of the job description's most frequent meaningful words found in
  the resume. This catches domain terms the vocabulary does not know ("fintech",
  "payments", "logistics").

An LLM, when available, only writes the human-facing parts: a short summary and resume
bullet suggestions for the gaps. Without one, rule-based suggestions are returned.
"""

from __future__ import annotations

import re
from collections import Counter

from pydantic import BaseModel, Field

from jdmatch.llm import LLM, parse_json
from jdmatch.skills import extract_skills

SKILL_WEIGHT = 0.7
KEYWORD_WEIGHT = 0.3
TOP_KEYWORDS = 25

STOPWORDS = set(
    """
    a about above after again all also am an and any are as at be because been before being
    below between both but by can could did do does doing down during each etc few for from
    further had has have having he her here hers him his how i if in into is it its itself
    just me more most my no nor not of off on once only or other our ours out over own same
    she should so some such than that the their theirs them then there these they this those
    through to too under until up very was we were what when where which while who whom why
    will with would you your yours
    ability able across work working works experience experienced years year strong good
    great excellent knowledge understanding skills skill team teams role candidate looking
    join must plus preferred required requirements responsibilities including using use
    build building develop developing development new well within per like etc help ensure
    """.split()
)


class MatchResult(BaseModel):
    score: int = Field(ge=0, le=100, description="Overall match, 0-100")
    skill_coverage: float = Field(ge=0, le=1)
    keyword_coverage: float = Field(ge=0, le=1)
    matched_skills: list[str]
    missing_skills: list[str]
    extra_skills: list[str] = Field(description="Skills in the resume the job did not ask for")
    missing_keywords: list[str]
    summary: str
    suggestions: list[str]
    llm_used: bool


def _tokens(text: str) -> list[str]:
    words = (t.rstrip(".-") for t in re.findall(r"[a-z][a-z+#.-]{2,}", text.lower()))
    return [w for w in words if len(w) > 2 and w not in STOPWORDS]


def top_keywords(text: str, n: int = TOP_KEYWORDS) -> list[str]:
    return [word for word, _ in Counter(_tokens(text)).most_common(n)]


def _rule_based_advice(missing_skills: list[str], score: int) -> tuple[str, list[str]]:
    if score >= 75:
        summary = "Strong match. Tailor the summary line to the role and lead with matched skills."
    elif score >= 50:
        summary = "Partial match. Close the top skill gaps before applying."
    else:
        summary = "Weak match. This role needs several skills the resume does not show yet."
    suggestions = [
        f"If you have used {skill}, add a bullet with a concrete result (what you built and "
        f"the measurable impact)."
        for skill in missing_skills[:5]
    ]
    if not suggestions:
        suggestions = ["Every required skill is covered. Quantify impact on your top 3 bullets."]
    return summary, suggestions


SYSTEM_PROMPT = (
    "You are a senior technical recruiter. You review a resume against a job description "
    "and give short, specific, honest advice. Never invent experience the candidate does "
    "not have. Reply with JSON only."
)


def _llm_advice(
    llm: LLM, resume: str, jd: str, missing_skills: list[str], score: int
) -> tuple[str, list[str]] | None:
    prompt = (
        f"Match score: {score}/100\n"
        f"Missing skills: {', '.join(missing_skills) or 'none'}\n\n"
        f"JOB DESCRIPTION:\n{jd[:2500]}\n\nRESUME:\n{resume[:3500]}\n\n"
        'Return JSON: {"summary": "<2 sentences on fit>", '
        '"suggestions": ["<up to 5 concrete resume edits>"]}'
    )
    try:
        data = parse_json(llm.complete(SYSTEM_PROMPT, prompt, json_mode=True))
    except Exception:  # network errors, timeouts, bad status: fall back quietly
        return None
    if not data:
        return None
    summary = data.get("summary")
    suggestions = data.get("suggestions")
    if not isinstance(summary, str) or not isinstance(suggestions, list):
        return None
    clean = [s.strip() for s in suggestions if isinstance(s, str) and s.strip()][:5]
    if not summary.strip() or not clean:
        return None
    return summary.strip(), clean


def match(resume: str, jd: str, llm: LLM | None = None) -> MatchResult:
    """Compare a resume with a job description."""
    if not resume.strip() or not jd.strip():
        raise ValueError("Both resume and job description text are required.")

    resume_skills = extract_skills(resume)
    jd_skills = extract_skills(jd)
    matched = sorted(resume_skills & jd_skills)
    missing = sorted(jd_skills - resume_skills)
    extra = sorted(resume_skills - jd_skills)

    skill_cov = len(matched) / len(jd_skills) if jd_skills else 1.0
    resume_tokens = set(_tokens(resume))
    keywords = top_keywords(jd)
    missing_kw = [k for k in keywords if k not in resume_tokens]
    kw_cov = (len(keywords) - len(missing_kw)) / len(keywords) if keywords else 1.0

    score = round(100 * (SKILL_WEIGHT * skill_cov + KEYWORD_WEIGHT * kw_cov))

    advice = _llm_advice(llm, resume, jd, missing, score) if llm else None
    llm_used = advice is not None
    summary, suggestions = advice or _rule_based_advice(missing, score)

    return MatchResult(
        score=score,
        skill_coverage=round(skill_cov, 3),
        keyword_coverage=round(kw_cov, 3),
        matched_skills=matched,
        missing_skills=missing,
        extra_skills=extra,
        missing_keywords=missing_kw[:10],
        summary=summary,
        suggestions=suggestions,
        llm_used=llm_used,
    )
