# Audio Tutor 🎧

An on-demand AI pipeline that researches a topic from reliable web sources, verifies and summarizes them with Claude, writes a spoken lesson script, narrates it to MP3 with a free neural voice, and emails it to you. Organized into **channels** — each subject has its own persona, trusted sources, and mode.

**Pipeline:** research → verify & summarize → script → narrate → email

**Cost per lesson:** only two small Claude Haiku API calls (typically a few cents or less). Search, article extraction, text-to-speech, and email are all free.

## Setup (one time, ~10 minutes)

1. **Install dependencies** (Python 3.10+):
   ```
   pip install -r requirements.txt
   ```

2. **Get an Anthropic API key** at https://console.anthropic.com and add a small amount of credit.

3. **Create a Gmail App Password** (so the script can send email without your real password):
   - Enable 2-Step Verification on your Google account.
   - Go to https://myaccount.google.com/apppasswords, create one, copy the 16-character code.

4. **Configure:** copy `.env.example` to `.env` and fill in your values.

## Usage

```
python main.py                          # next finance curriculum lesson
python main.py --channel ai             # this week's AI briefing (fresh each run)
python main.py --channel ai "AI agents" # custom AI topic (searches recent news)
python main.py "how ETFs work"          # custom finance topic
python main.py --no-email               # test run: saves the MP3 locally, no email
python main.py --topics                 # view all channels + progress
```

## Channels

- **finance** (default) — curriculum mode: 18 structured lessons from budgeting through valuation and central banks, progress tracked in `progress.json`.
- **ai** — news mode: every run searches the *past week* of AI news and produces a fresh dated briefing covering top announcements, new tools, real-world use cases, and honest limitations. Nothing to track — run it weekly.

**Adding your own channel** takes ~10 lines: open `channels.py`, copy an existing `Channel` definition, change the persona, trusted domains, and either a `curriculum` list (structured subjects) or `news_mode=True` with a topic template (fast-moving subjects), and add it to `CHANNELS`.

Lessons (MP3 + script text) are also saved in `output/` and progress in `progress.json`.

## Customizing

- **Voice:** set `TTS_VOICE` in `.env`. List free voices with `edge-tts --list-voices` (e.g. `en-US-AriaNeural`, `en-GB-RyanNeural`, `en-PH-JamesNeural`).
- **Lesson length:** adjust `SCRIPT_MAX_TOKENS` in `config.py`.
- **Cost dials:** `MAX_SOURCES` and `MAX_CHARS_PER_SOURCE` in `config.py` control how much text goes to the LLM.
- **Trusted sites:** edit each channel's `preferred_domains` in `channels.py`.

## Troubleshooting

- **Gmail login fails:** you must use an App Password, not your normal password, and 2FA must be enabled.
- **No sources found:** rephrase the topic more descriptively, or increase `num_results` in `pipeline/research.py`.
- **edge-tts errors:** it needs internet access; also try upgrading it (`pip install -U edge-tts`) as Microsoft occasionally changes endpoints.

## Later: automating it

### Trigger from your phone (GitHub Actions — free, no server)

The repo includes `.github/workflows/lesson.yml`. Setup once:

1. Push this project to your own GitHub repo. Make it private if you don't want your lesson progress to be public. Never push `.env`: it's for local use only, and the workflow uses repo secrets instead.
2. In the repo: **Settings → Secrets and variables → Actions → New repository secret**. Add four secrets with the same values as your `.env`: `ANTHROPIC_API_KEY`, `GMAIL_ADDRESS`, `GMAIL_APP_PASSWORD`, `RECIPIENT_EMAIL`.
3. Install the **GitHub mobile app**, open your repo → Actions → "Generate Finance Lesson" → **Run workflow**. Optionally type a custom topic, or leave it empty for the next curriculum lesson. Two to three minutes later, the lesson is in your inbox.

Progress syncs automatically: the workflow commits `progress.json` back to the repo after each successful run, so phone-triggered and Mac-triggered runs share the same curriculum position (run `git pull` on your Mac to sync).

To get lessons on a schedule instead of on-demand, uncomment the `schedule:` block in `lesson.yml`.

*Note: the lessons are general financial education, not personalized financial advice.*
