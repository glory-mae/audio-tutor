"""Stage 4 — Narration: convert the script to an MP3 using edge-tts.

edge-tts uses Microsoft Edge's online neural voices — natural sounding and
completely free. Try other voices with:  edge-tts --list-voices
Good options: en-US-AndrewNeural, en-US-AriaNeural, en-GB-RyanNeural.
"""
import asyncio
from pathlib import Path

import edge_tts

from config import TTS_VOICE


async def _generate(script: str, output_path: Path) -> None:
    communicate = edge_tts.Communicate(script, TTS_VOICE)
    await communicate.save(str(output_path))


def narrate(script: str, output_path: Path) -> Path:
    print(f"  Generating audio with voice {TTS_VOICE} (free)...")
    asyncio.run(_generate(script, output_path))
    size_mb = output_path.stat().st_size / 1_000_000
    print(f"  Audio saved: {output_path.name} ({size_mb:.1f} MB)")
    return output_path
