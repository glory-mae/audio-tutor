"""Channel definitions — each learning subject is a "channel" with its own
persona, trusted domains, and either a fixed curriculum or a news mode.

- Curriculum mode: works through a fixed topic list, tracking progress.
- News mode: every run searches RECENT content and builds a fresh dated briefing.

To add a new subject, define a Channel here and add it to CHANNELS.
"""
import time
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Channel:
    key: str
    name: str
    email_prefix: str
    news_mode: bool
    researcher_persona: str        # system prompt for the verify/summarize stage
    educator_persona: str          # system prompt for the scriptwriting stage
    analysis_focus: str            # what to extract from sources
    script_structure: str          # how the audio lesson should flow
    closing_line: str              # spoken disclaimer/sign-off instruction
    preferred_domains: tuple = ()
    curriculum: tuple = ()         # curriculum mode only
    news_topic_template: str = ""  # news mode only; {date} is filled in
    search_suffix: str = "explained guide"

    def current_topic(self) -> str:
        """News-mode channels generate a fresh dated topic each run."""
        return self.news_topic_template.format(date=time.strftime("%B %d, %Y"))


FINANCE = Channel(
    key="finance",
    name="Finance & Investing",
    email_prefix="🎧 Finance Lesson",
    news_mode=False,
    researcher_persona=(
        "You are a meticulous financial education researcher. You verify sources "
        "and extract accurate, beginner-friendly learning material. You never "
        "invent facts, and you flag anything promotional, biased, or unreliable."
    ),
    educator_persona=(
        "You are an engaging financial educator writing scripts for an audio-only "
        "learning podcast. Your listener is a motivated beginner. You explain "
        "clearly, use relatable analogies and concrete numeric examples, and never "
        "use visual references (\"as you can see\", charts, bullet lists). You write "
        "in plain spoken prose that sounds natural when read aloud by text-to-speech."
    ),
    analysis_focus=(
        "the key facts, concepts, definitions, examples, and practical takeaways "
        "a beginner-to-intermediate learner should know"
    ),
    script_structure=(
        "- A warm 2-3 sentence hook explaining why this topic matters to the listener.\n"
        "- The core concepts, taught step by step with analogies and a worked numeric "
        "example where natural.\n"
        "- Practical takeaways the listener can act on.\n"
        "- A brief recap and one sentence teasing that more lessons are coming."
    ),
    closing_line=(
        "End with a one-sentence reminder that this is general education, "
        "not personalized financial advice."
    ),
    preferred_domains=(
        "investopedia.com", "investor.gov", "sec.gov", "morningstar.com",
        "fidelity.com", "vanguard.com", "schwab.com", "nerdwallet.com",
        "federalreserve.gov", "imf.org", "worldbank.org", "bogleheads.org",
        "corporatefinanceinstitute.com", "khanacademy.org",
    ),
    curriculum=(
        # --- Foundations ---
        "Personal finance basics: budgeting, emergency funds, and cash flow",
        "How compound interest works and why time in the market matters",
        "Understanding inflation and its effect on savings and purchasing power",
        "Debt explained: good debt vs bad debt, interest rates, and paying it down",
        # --- Investment building blocks ---
        "What are stocks and how does the stock market work",
        "What are bonds and how fixed income investing works",
        "Mutual funds vs ETFs vs index funds: differences, fees, and which to choose",
        "Risk and return: diversification and asset allocation for beginners",
        "Dollar-cost averaging vs lump-sum investing",
        # --- Practical investing ---
        "How to read basic financial statements: income statement, balance sheet, cash flow",
        "Fundamental analysis: valuing a company with P/E, P/B, and other key ratios",
        "Dividend investing: how dividends work and building income portfolios",
        "Retirement investing: pension funds, index strategies, and long-term planning",
        # --- Broader literacy ---
        "How central banks and interest rate decisions affect your investments",
        "Common investing mistakes and behavioral biases to avoid",
        "REITs and real estate investing fundamentals",
        "Understanding taxes on investments and tax-efficient investing basics",
        "How to evaluate and avoid investment scams and too-good-to-be-true offers",
    ),
)

AI = Channel(
    key="ai",
    name="AI News & Tools",
    email_prefix="🎧 AI Briefing",
    news_mode=True,
    researcher_persona=(
        "You are a sharp technology analyst who tracks artificial intelligence. "
        "You verify sources, separate real developments from hype and marketing, "
        "and extract what actually matters. You never invent facts, and you flag "
        "anything promotional, speculative, or unreliable."
    ),
    educator_persona=(
        "You are the host of a weekly audio briefing on artificial intelligence for "
        "a curious, non-expert listener who wants to stay current. You are clear, "
        "grounded, and honest about hype versus substance. You never use visual "
        "references, and you write in plain spoken prose that sounds natural when "
        "read aloud by text-to-speech."
    ),
    analysis_focus=(
        "the noteworthy recent developments: news and announcements, newly released "
        "tools or models, concrete real-world use cases showing how they are useful, "
        "and their current limitations, risks, or caveats. Prefer items from the "
        "last couple of weeks; note dates where available"
    ),
    script_structure=(
        "- A quick 2-3 sentence opening on what stood out in AI recently.\n"
        "- The top news and announcements, explained in plain language with why "
        "each matters.\n"
        "- New tools or models worth knowing, with concrete use cases of how a "
        "regular person or professional could benefit.\n"
        "- An honest segment on limitations, caveats, or risks behind the headlines.\n"
        "- A brief recap of the two or three things worth remembering this week."
    ),
    closing_line=(
        "End with one sentence noting that AI moves fast and details may have "
        "changed since these sources were published."
    ),
    preferred_domains=(
        "technologyreview.com", "arstechnica.com", "theverge.com", "wired.com",
        "techcrunch.com", "venturebeat.com", "reuters.com", "nature.com",
        "arxiv.org", "huggingface.co", "openai.com", "anthropic.com",
        "deepmind.google", "blog.google", "microsoft.com", "ieee.org",
    ),
    news_topic_template="What's new in AI — news, tools, use cases, and limitations ({date})",
    search_suffix="",
)

CHANNELS: dict[str, Channel] = {c.key: c for c in (FINANCE, AI)}
DEFAULT_CHANNEL = "finance"
