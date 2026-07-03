"""Audio Tutor — an on-demand agentic learning pipeline with multiple channels.

Usage:
    python main.py                            # next finance curriculum topic
    python main.py --channel ai               # this week's AI briefing (fresh each run)
    python main.py --channel ai "agents"      # custom AI topic (still recent-news search)
    python main.py "how ETFs work"            # custom finance topic
    python main.py --no-email                 # generate audio but skip emailing
    python main.py --topics                   # show channels, curricula, progress

Pipeline: research -> verify & summarize -> script -> narrate -> email
"""
import re
import sys
import time

import config
import curriculum
from channels import CHANNELS, DEFAULT_CHANNEL, Channel
from pipeline.analyze import verify_and_summarize
from pipeline.deliver import send_lesson
from pipeline.narrate import narrate
from pipeline.research import gather_sources
from pipeline.scriptwriter import write_script


def _slug(topic: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")[:60]


def _show_progress() -> None:
    for ch in CHANNELS.values():
        print(f"\n== {ch.name} (--channel {ch.key}) ==")
        if ch.news_mode:
            print("News mode: every run builds a fresh briefing from the past week.")
            continue
        done = set(curriculum.completed_topics(ch))
        for i, t in enumerate(ch.curriculum, 1):
            mark = "x" if t in done else " "
            print(f"[{mark}] {i:2d}. {t}")


def run(channel: Channel, topic: str, send_email: bool = True) -> None:
    print(f"\n=== Audio Tutor | {channel.name} ===\nTopic: {topic}\n")

    print("[1/5] Researching...")
    sources = gather_sources(topic, channel)
    if not sources:
        sys.exit("No readable sources found. Try rephrasing the topic.")

    print("\n[2/5] Verifying & summarizing...")
    analysis = verify_and_summarize(topic, sources, channel)
    if not analysis.get("reliable_sources"):
        sys.exit("No sources passed the reliability check. Try a different topic phrasing.")

    print("\n[3/5] Writing the script...")
    script = write_script(topic, analysis, channel)

    print("\n[4/5] Narrating...")
    stamp = time.strftime("%Y%m%d-%H%M")
    audio_path = config.OUTPUT_DIR / f"{stamp}-{channel.key}-{_slug(topic)}.mp3"
    narrate(script, audio_path)
    (audio_path.with_suffix(".md")).write_text(f"# {topic}\n\n{script}\n", encoding="utf-8")

    if send_email:
        print("\n[5/5] Delivering...")
        send_lesson(topic, script, audio_path, analysis, channel)
    else:
        print("\n[5/5] Skipping email (--no-email).")

    curriculum.mark_completed(channel, topic)
    print(f"\nDone. Audio: {audio_path}")


def main() -> None:
    args = sys.argv[1:]

    if "--topics" in args:
        _show_progress()
        return

    # --channel <key>
    channel_key = DEFAULT_CHANNEL
    if "--channel" in args:
        i = args.index("--channel")
        if i + 1 >= len(args):
            sys.exit(f"--channel needs a value. Available: {', '.join(CHANNELS)}")
        channel_key = args[i + 1].lower()
        del args[i:i + 2]
    if channel_key not in CHANNELS:
        sys.exit(f"Unknown channel '{channel_key}'. Available: {', '.join(CHANNELS)}")
    channel = CHANNELS[channel_key]

    send_email = "--no-email" not in args
    args = [a for a in args if not a.startswith("--")]

    if send_email:
        missing = config.validate()
    else:
        missing = [m for m in config.validate() if m == "ANTHROPIC_API_KEY"]
    if missing:
        sys.exit(f"Missing settings in .env: {', '.join(missing)} (see .env.example)")

    topic = " ".join(args).strip()
    if not topic:
        if channel.news_mode:
            topic = channel.current_topic()
        else:
            topic = curriculum.next_topic(channel)
            if not topic:
                sys.exit("Curriculum complete! Pass a custom topic: "
                         f"python main.py --channel {channel.key} \"your topic\"")

    run(channel, topic, send_email=send_email)


if __name__ == "__main__":
    main()
