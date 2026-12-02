# Resume ↔ JD Matcher

[![CI](https://github.com/dksingh413/resume-jd-matcher/actions/workflows/ci.yml/badge.svg)](https://github.com/dksingh413/resume-jd-matcher/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

![Resume ↔ JD Matcher](docs/cover.jpg)

Score a resume against a job description, see exactly which skills and terms are missing, and
get rewrite suggestions from a **local LLM**. It runs for free on your own machine with
[Ollama](https://ollama.com), and it still works with no model at all.

```text
$ jdmatch examples/resume.txt examples/jd.txt --no-llm
Match score: 63/100
  Skills   [##############------] 68%
  Keywords [##########----------] 52%

Matched skills : AWS, Agile, CI/CD, Docker, LLMs, Next.js, Node.js, PostgreSQL, Prompt Engineering, React, Redis, Team Leadership, TypeScript
Missing skills : AI Agents, FastAPI, Kubernetes, Python, RAG, Vector Databases
Missing terms  : python, services, rag, products, saas, frontend, fastapi, backend, design, retrieval

Summary: Partial match. Close the top skill gaps before applying.
```

## Why it is built this way

| Decision | Reason |
| --- | --- |
| **The score is deterministic** (70% skill coverage + 30% keyword coverage) | A score has to be explainable and repeatable. An LLM gives a different number on every run. |
| **The LLM only writes the advice** (summary and bullet suggestions) | Language is what models are good at. Numbers are not. |
| **Skill vocabulary with aliases** (`k8s` → Kubernetes, `nodejs` → Node.js) | Resumes and job posts spell skills differently. Matching respects word boundaries, so `Java` never matches `JavaScript`. |
| **Graceful fallback** | If Ollama is down, slow or returns broken JSON, you still get rule-based advice. The tests cover each failure path. |

## Quick start

```bash
git clone https://github.com/dksingh413/resume-jd-matcher && cd resume-jd-matcher
uv sync                                   # or: pip install -e .
uv run jdmatch examples/resume.txt examples/jd.txt
```

Optional, for AI-written advice (free, local):

```bash
ollama pull qwen2.5:1.5b                  # any Ollama chat model works: CHAT_MODEL=llama3.2
uv run jdmatch my-resume.pdf job.txt      # PDF, TXT and MD files are supported
```

### HTTP API

```bash
uv run uvicorn jdmatch.api:app --reload
curl -s localhost:8000/match -H 'content-type: application/json' \
  -d '{"resume_text": "Python, FastAPI, AWS", "jd_text": "Need Python and Kubernetes", "use_llm": false}'
```

Interactive docs are at `http://localhost:8000/docs`.

## Configuration

| Variable | Default | Meaning |
| --- | --- | --- |
| `LLM_PROVIDER` | `auto` | `auto` uses Ollama if it is running, `ollama` forces it, `none` turns it off |
| `CHAT_MODEL` | `qwen2.5:1.5b` | Any Ollama chat model |
| `OLLAMA_URL` | `http://localhost:11434` | Ollama server |
| `LLM_TIMEOUT` | `300` | Seconds. Small CPU-only machines are slow. |

## Project layout

```text
src/jdmatch/
  skills.py    skill vocabulary + alias matching
  matcher.py   scoring, gap analysis, LLM advice with fallback
  llm.py       tiny Ollama client (no SDK needed)
  readers.py   PDF / text loading
  cli.py       command line
  api.py       FastAPI app
tests/         18 tests: matching rules, scoring, LLM failure modes, API, CLI
```

## Tests

```bash
uv run pytest      # runs offline; CI runs on Python 3.10, 3.12 and 3.13
uv run ruff check .
```

## Roadmap

- Section-aware parsing (experience vs. skills list) to weight recent experience higher
- Seniority signals (years, "led", scope) in the score
- A small web UI for drag-and-drop uploads

## License

MIT © Dharmendra Kumar Singh
