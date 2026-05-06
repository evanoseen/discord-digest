# Discord Digest

Generate weekly AI-powered summaries of Discord channel activity. Works with any Discord server and any set of channels. Outputs a structured digest as markdown and `.docx`.

## How it works

1. Export channel messages using [DiscordChatExporter](https://github.com/Tyrrrz/DiscordChatExporter) (no bot required — works as a regular server member)
2. Import the exports into a local database
3. Run the summarizer — Claude reads the week's messages and produces a structured digest

## Setup

**1. Install dependencies**
```bash
pip install -r requirements.txt
```

**2. Configure your server and channels**
```bash
cp config.example.yaml config.yaml
```

Edit `config.yaml`:
```yaml
server_name: "Your Discord Server"
channels:
  - "general"
  - "announcements"
summary_description: "community discussions for content strategy"
delivery_day: "Friday"
```

**3. Set your Anthropic API key**
```bash
cp .env.example .env
# Add your ANTHROPIC_API_KEY to .env
export ANTHROPIC_API_KEY=sk-ant-...
```

## Weekly workflow

**Step 1 — Export channels from Discord**

1. Download [DiscordChatExporter](https://github.com/Tyrrrz/DiscordChatExporter) (CLI or GUI)
2. Get your Discord user token from the browser DevTools Network tab (Authorization header)
3. Export your target channels as JSON

**Step 2 — Import messages**
```bash
python parse_export.py channel-one.json channel-two.json
```

**Step 3 — Generate the digest**
```bash
python summarizer.py
```

Output is saved to `summaries/summary_YYYY-MM-DD.docx`.

To look back further than 7 days:
```bash
python summarizer.py --days 14
```

## Output structure

Each weekly digest includes:

- **Top Themes** — the 3-5 main topics members discussed
- **Common Questions** — questions that came up frequently or went unanswered
- **Content Opportunities** — topics that could become posts, videos, or resources
- **Suggested Replies** — specific threads that deserve a direct response

## Privacy

- All data stays local. No messages are stored anywhere except your local `messages.db`
- The `.gitignore` excludes all export files, the database, and `config.yaml`
- No email integration — the workflow is entirely local CLI

## Requirements

- Python 3.10+
- Anthropic API key
- [DiscordChatExporter](https://github.com/Tyrrrz/DiscordChatExporter) for exports
