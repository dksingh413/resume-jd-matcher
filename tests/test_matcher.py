from pathlib import Path

import pytest

from jdmatch.matcher import match

EXAMPLES = Path(__file__).parent.parent / "examples"


class FakeLLM:
    def __init__(self, reply: str = "", fail: bool = False) -> None:
        self.reply = reply
        self.fail = fail
        self.calls = 0

    def complete(self, system: str, prompt: str, *, json_mode: bool = False) -> str:
        self.calls += 1
        if self.fail:
            raise TimeoutError("model timed out")
        return self.reply


@pytest.fixture
def sample():
    return (EXAMPLES / "resume.txt").read_text(), (EXAMPLES / "jd.txt").read_text()


def test_example_scores_and_gaps(sample):
    result = match(*sample)
    assert 40 <= result.score <= 90
    assert {"React", "Next.js", "TypeScript", "AWS"} <= set(result.matched_skills)
    assert {"Python", "FastAPI", "RAG", "Kubernetes"} <= set(result.missing_skills)
    assert not result.llm_used
    assert result.suggestions


def test_identical_text_scores_100():
    text = "Python FastAPI developer with Docker, AWS and PostgreSQL experience in fintech."
    assert match(text, text).score == 100


def test_empty_input_raises():
    with pytest.raises(ValueError):
        match("   ", "Python developer")


def test_uses_llm_advice_when_valid(sample):
    llm = FakeLLM('{"summary": "Good fit.", "suggestions": ["Add a RAG project."]}')
    result = match(*sample, llm=llm)
    assert result.llm_used
    assert result.summary == "Good fit."
    assert result.suggestions == ["Add a RAG project."]


@pytest.mark.parametrize(
    "llm",
    [
        FakeLLM("not json at all"),
        FakeLLM('{"summary": "", "suggestions": []}'),
        FakeLLM('{"summary": 1, "suggestions": "x"}'),
        FakeLLM(fail=True),
    ],
)
def test_falls_back_when_llm_misbehaves(sample, llm):
    result = match(*sample, llm=llm)
    assert llm.calls == 1
    assert not result.llm_used
    assert result.suggestions


def test_score_is_same_with_or_without_llm(sample):
    llm = FakeLLM('{"summary": "x", "suggestions": ["y"]}')
    assert match(*sample).score == match(*sample, llm=llm).score
