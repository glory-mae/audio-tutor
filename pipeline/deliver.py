"""Stage 5 — Delivery: email the MP3 (plus the script and sources) via Gmail SMTP.

Free. Requires a Gmail App Password (see README). Gmail's attachment limit is
25 MB; a 10-minute MP3 is roughly 5-10 MB, comfortably under it.
"""
import smtplib
from email.message import EmailMessage
from pathlib import Path

from channels import Channel
from config import GMAIL_ADDRESS, GMAIL_APP_PASSWORD, RECIPIENT_EMAIL


def send_lesson(topic: str, script: str, audio_path: Path, analysis: dict, channel: Channel) -> None:
    msg = EmailMessage()
    msg["Subject"] = f"{channel.email_prefix}: {topic}"
    msg["From"] = GMAIL_ADDRESS
    msg["To"] = RECIPIENT_EMAIL

    sources = analysis.get("reliable_sources", [])
    source_lines = "\n".join(f"- {s.get('title')}: {s.get('url')}" for s in sources)

    msg.set_content(
        f"Your audio lesson on \"{topic}\" is attached.\n\n"
        "The full script is attached as a Markdown file if you want to read along.\n\n"
        f"Sources used (verified):\n{source_lines}\n\n"
        "This is general educational content generated from public sources."
    )

    msg.add_attachment(
        audio_path.read_bytes(),
        maintype="audio",
        subtype="mpeg",
        filename=audio_path.name,
    )

    script_md = (
        f"# {topic}\n\n{script}\n\n---\n\n## Sources\n\n{source_lines}\n"
    )
    msg.add_attachment(
        script_md.encode("utf-8"),
        maintype="text",
        subtype="markdown",
        filename=audio_path.with_suffix(".md").name,
    )

    print(f"  Emailing lesson to {RECIPIENT_EMAIL}...")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
        smtp.send_message(msg)
    print("  Email sent.")
