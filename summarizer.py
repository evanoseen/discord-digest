"""
Generates a weekly summary of Discord channel activity using Claude AI.
Reads config.yaml for server/channel names. Outputs markdown and .docx.

Usage: python summarizer.py [--days N]
"""

import argparse
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml
from anthropic import Anthropic
from db import get_messages_since

client = Anthropic()


def load_config() -> dict:
    config_path = Path(__file__).parent / "config.yaml"
    if not config_path.exists():
        raise FileNotFoundError(
            "config.yaml not found. Copy config.example.yaml to config.yaml and fill it in."
        )
    with open(config_path) as f:
        return yaml.safe_load(f)


def build_transcript(messages: list[dict]) -> str:
    if not messages:
        return "(no messages this week)"

    lines = []
    current_channel = None
    for msg in messages:
        if msg["channel_name"] != current_channel:
            current_channel = msg["channel_name"]
            lines.append(f"\n## #{current_channel}\n")
        ts = msg["timestamp"][:16].replace("T", " ")
        lines.append(f"[{ts}] {msg['author']}: {msg['content']}")

    return "\n".join(lines)


def generate_weekly_summary(days: int = 7) -> str:
    config = load_config()
    server_name = config.get("server_name", "Discord Server")
    description = config.get("summary_description", "community discussions")

    since = datetime.now(timezone.utc) - timedelta(days=days)
    messages = get_messages_since(since)
    transcript = build_transcript(messages)

    channels = ", ".join(f"#{c}" for c in config.get("channels", []))

    prompt = f"""You are analyzing member discussions from the {server_name} Discord server.
{'The channels monitored are: ' + channels + '.' if channels else ''}

Here are all messages from the past {days} days:

{transcript}

Produce a structured weekly summary focused on {description}. Include these sections:
1. **Top Themes** - the 3-5 main topics members discussed this week
2. **Pain Points & Questions** - what are members struggling with, confused about, or asking repeatedly? What went unanswered? Be specific about the friction.
3. **CyberSeek.org Opportunities** - based on the pain points above, how could a career resource like CyberSeek.org (job role data, salary ranges, skill gap tools, regional demand maps) directly help? Name the specific feature or data type that maps to each pain point.
4. **Blog Post Topics** - 3-5 specific post titles or video ideas that would directly address what this audience is asking. Make them concrete and searchable.
5. **Suggested Replies** - specific threads or questions that deserve a direct response from the team

Be concise and actionable."""

    response = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}],
    )

    return response.content[0].text


def save_as_docx(summary: str, date_str: str, config: dict) -> str:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    server_name = config.get("server_name", "Discord Server")
    channels = ", ".join(f"#{c}" for c in config.get("channels", []))

    doc = Document()

    title = doc.add_heading(f"Weekly Discord Digest — {date_str}", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    subtitle_text = server_name
    if channels:
        subtitle_text += f" | {channels}"
    subtitle_text += f" | Week of {date_str}"
    subtitle = doc.add_paragraph(subtitle_text)
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph()

    for line in summary.split("\n"):
        if line.startswith("## "):
            doc.add_heading(line[3:], level=1)
        elif line.startswith("### "):
            doc.add_heading(line[4:], level=2)
        elif line.startswith("- **"):
            p = doc.add_paragraph(style="List Bullet")
            parts = line[2:].split("**")
            for i, part in enumerate(parts):
                run = p.add_run(part)
                if i % 2 == 1:
                    run.bold = True
        elif line.startswith("- "):
            doc.add_paragraph(line[2:], style="List Bullet")
        elif line.strip():
            doc.add_paragraph(line)

    output_dir = Path(__file__).parent / "summaries"
    output_dir.mkdir(exist_ok=True)
    filename = output_dir / f"summary_{date_str}.docx"
    doc.save(filename)
    return str(filename)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate weekly Discord digest")
    parser.add_argument("--days", type=int, default=7, help="Number of days to look back (default: 7)")
    args = parser.parse_args()

    config = load_config()
    summary = generate_weekly_summary(days=args.days)
    print(summary)

    date_str = datetime.now().strftime("%Y-%m-%d")
    filename = save_as_docx(summary, date_str, config)
    print(f"\nSaved to {filename}")
