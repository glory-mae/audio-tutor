"""Per-channel curriculum progress. Curricula themselves live in channels.py;
this module only tracks which topics are completed, in progress.json.

Format: {"finance": ["topic 1", ...], "ai": [...]}
(Automatically migrates the old single-channel {"completed": [...]} format.)
"""
import json

from channels import Channel
from config import PROGRESS_FILE


def _load_all() -> dict[str, list[str]]:
    if not PROGRESS_FILE.exists():
        return {}
    data = json.loads(PROGRESS_FILE.read_text())
    if "completed" in data:  # legacy single-channel format -> finance
        return {"finance": data["completed"]}
    return data


def completed_topics(channel: Channel) -> list[str]:
    return _load_all().get(channel.key, [])


def next_topic(channel: Channel) -> str | None:
    """First curriculum topic not yet completed, or None if finished."""
    done = completed_topics(channel)
    for topic in channel.curriculum:
        if topic not in done:
            return topic
    return None


def mark_completed(channel: Channel, topic: str) -> None:
    if channel.news_mode:
        return  # news briefings are fresh each run; nothing to track
    data = _load_all()
    done = data.setdefault(channel.key, [])
    if topic not in done:
        done.append(topic)
    PROGRESS_FILE.write_text(json.dumps(data, indent=2))
