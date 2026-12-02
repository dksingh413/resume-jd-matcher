"""Command line entry point: `jdmatch RESUME JD [--json] [--no-llm]`."""

from __future__ import annotations

import argparse
import os
import sys

from jdmatch.llm import get_llm
from jdmatch.matcher import MatchResult, match
from jdmatch.readers import read_text


def _bar(value: float, width: int = 20) -> str:
    filled = round(value * width)
    return "#" * filled + "-" * (width - filled)


def render(result: MatchResult) -> str:
    lines = [
        f"Match score: {result.score}/100",
        f"  Skills   [{_bar(result.skill_coverage)}] {result.skill_coverage:.0%}",
        f"  Keywords [{_bar(result.keyword_coverage)}] {result.keyword_coverage:.0%}",
        "",
        f"Matched skills : {', '.join(result.matched_skills) or '-'}",
        f"Missing skills : {', '.join(result.missing_skills) or '-'}",
        f"Missing terms  : {', '.join(result.missing_keywords) or '-'}",
        "",
        f"Summary: {result.summary}",
        "",
        "Suggestions:",
        *[f"  {i}. {s}" for i, s in enumerate(result.suggestions, 1)],
        "",
        f"(advice by {'local LLM' if result.llm_used else 'rule-based fallback'})",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="jdmatch", description=__doc__)
    parser.add_argument("resume", help="Resume file (.pdf, .txt, .md)")
    parser.add_argument("jd", help="Job description file (.pdf, .txt, .md)")
    parser.add_argument("--json", action="store_true", help="Print the result as JSON")
    parser.add_argument("--no-llm", action="store_true", help="Skip the LLM, rules only")
    args = parser.parse_args(argv)

    if args.no_llm:
        os.environ["LLM_PROVIDER"] = "none"
    try:
        result = match(read_text(args.resume), read_text(args.jd), llm=get_llm())
    except (FileNotFoundError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(result.model_dump_json(indent=2) if args.json else render(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
