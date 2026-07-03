"""Stage 3 — Scriptwriting: turn the verified key points into one cohesive,
conversational audio lesson script, using the channel's persona and structure.

Only the small distilled analysis is sent here (not the full source text),
which keeps this call cheap.
"""
import json

from anthropic import Anthropic

from channels import Channel
from config import ANTHROPIC_API_KEY, CLAUDE_MODEL, SCRIPT_MAX_TOKENS

_PROMPT = """Write a single cohesive audio script (roughly 1200-1600 words, \
about 8-10 minutes spoken) on: "{topic}"

Base it strictly on this verified research — do not add facts beyond it:
{analysis}

Structure (but do NOT include headings or labels in the output):
{structure}

Rules:
- Output ONLY the spoken script text. No markdown, no headings, no stage directions, no asterisks.
- Spell things the way they should be spoken (say "seven percent", not "7%").
- {closing}"""


def write_script(topic: str, analysis: dict, channel: Channel) -> str:
    client = Anthropic(api_key=ANTHROPIC_API_KEY)
    print("  Asking Claude to write the audio script...")
    response = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=SCRIPT_MAX_TOKENS,
        system=channel.educator_persona,
        messages=[{
            "role": "user",
            "content": _PROMPT.format(
                topic=topic,
                analysis=json.dumps(analysis, indent=2),
                structure=channel.script_structure,
                closing=channel.closing_line,
            ),
        }],
    )
    script = response.content[0].text.strip()
    print(f"  Script ready: {len(script.split())} words.")
    return script
