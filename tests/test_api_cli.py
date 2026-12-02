from pathlib import Path

from fastapi.testclient import TestClient

from jdmatch.api import app
from jdmatch.cli import main

EXAMPLES = Path(__file__).parent.parent / "examples"
client = TestClient(app)


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_match_endpoint():
    resp = client.post(
        "/match",
        json={
            "resume_text": (EXAMPLES / "resume.txt").read_text(),
            "jd_text": (EXAMPLES / "jd.txt").read_text(),
            "use_llm": False,
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert 0 <= body["score"] <= 100
    assert "Python" in body["missing_skills"]


def test_match_endpoint_rejects_blank():
    resp = client.post("/match", json={"resume_text": " ", "jd_text": "x", "use_llm": False})
    assert resp.status_code == 422


def test_cli_text_output(capsys):
    code = main([str(EXAMPLES / "resume.txt"), str(EXAMPLES / "jd.txt"), "--no-llm"])
    assert code == 0
    assert "Match score:" in capsys.readouterr().out


def test_cli_missing_file(capsys):
    assert main(["nope.txt", str(EXAMPLES / "jd.txt"), "--no-llm"]) == 1
    assert "not found" in capsys.readouterr().err
