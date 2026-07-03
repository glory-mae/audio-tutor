"""Stage 2 — Verify & summarize: Claude assesses each source's reliability,
discards weak ones, and distills the rest into verified key learning points.

This is the only stage that sends the full (capped) source text to the LLM.
The next stage receives only the small distilled output, keeping costs low.
"""
import json

from anthropic import Anthropic

from channels import Channel
from config import ANALYSIS_MAX_TOKENS, ANTHROPIC_API_KEY, CLAUDE_MODEL
from pipeline.research import Source

_PROMPT = """Topic to cover: {topic}

Below are web sources gathered for this topic. For each source:
1. Judge its reliability (established educational/government/institutional/reputable news sites are reliable; promotional content, hype pieces, or sales pages are not).
2. Use ONLY reliable sources to extract {focus}.

Keep the output compact: at most 12 key_points, 8 definitions, and 6 practical_takeaways, each one concise (one sentence where possible). Reasons for accepting/rejecting sources must be under 15 words each.

Respond ONLY with JSON (no markdown fences, no preamble) in this exact shape:
{{
  "reliable_sources": [{{"title": "...", "url": "...", "reason": "..."}}],
  "rejected_sources": [{{"title": "...", "url": "...", "reason": "..."}}],
  "key_points": ["...", "..."],
  "definitions": [{{"term": "...", "meaning": "..."}}],
  "practical_takeaways": ["...", "..."]
}}

SOURCES:
{sources}"""


def _format_sources(sources: list[Source]) -> str:
    blocks = []
    for i, s in enumerate(sources, 1):
        date = f"\nPublished: {s.date}" if s.date else ""
        blocks.append(f"--- SOURCE {i} ---\nTitle: {s.title}\nURL: {s.url}{date}\nContent:\n{s.text}")
    return "\n\n".join(blocks)


def _parse_json(raw: str) -> dict:
    """Parse Claude's response defensively: strip fences, isolate the JSON block."""
    raw = raw.strip()
    raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    start, end = raw.find("{"), raw.rfind("}")
    if start == -1 or end == -1:
        raise json.JSONDecodeError("No JSON object found", raw, 0)
    return json.loads(raw[start:end + 1])


def verify_and_summarize(topic: str, sources: list[Source], channel: Channel) -> dict:
    client = Anthropic(api_key=ANTHROPIC_API_KEY)
    print("  Asking Claude to verify sources and extract key points...")

    prompt = _PROMPT.format(
        topic=topic,
        focus=channel.analysis_focus,
        sources=_format_sources(sources),
    )
    max_tokens = ANALYSIS_MAX_TOKENS
    analysis = None

    for attempt in range(2):
        response = client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=max_tokens,
            system=channel.researcher_persona,
            messages=[{"role": "user", "content": prompt}],
        )
        raw = response.content[0].text
        if response.stop_reason == "max_tokens":
            # Response was cut off mid-JSON — retry once with a bigger budget.
            print("  Response truncated, retrying with a larger output budget...")
            max_tokens *= 2
            continue
        try:
            analysis = _parse_json(raw)
            break
        except json.JSONDecodeError:
            print("  Response wasn't valid JSON, retrying once...")

    if analysis is None:
        raise RuntimeError("Could not get valid JSON from the analysis step after retrying.")

    kept = len(analysis.get("reliable_sources", []))
    dropped = len(analysis.get("rejected_sources", []))
    print(f"  Kept {kept} reliable source(s), rejected {dropped}.")
    return analysis
