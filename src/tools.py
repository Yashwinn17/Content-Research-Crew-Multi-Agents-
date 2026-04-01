"""
Tools for the Content Research Crew.
Primary: TavilySearchTool (web search)
Utilities: word count, keyword density, readability helpers
"""
import os
import re

from crewai_tools import TavilySearchTool
from crewai.tools import tool


# ---------------------------------------------------------------------------
# Tavily Search (primary research tool)
# ---------------------------------------------------------------------------

def get_tavily_tool(max_results: int = 5) -> TavilySearchTool:
    """
    Returns configured Tavily search tool.
    Requires TAVILY_API_KEY in environment.
    Free tier: 1000 searches/month — enough for dev.
    """
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "TAVILY_API_KEY not set.\n"
            "Get a free key at: https://app.tavily.com\n"
            "Then add TAVILY_API_KEY=<key> to your .env file."
        )
    return TavilySearchTool(
        api_key=api_key,
        max_results=max_results,
    )


# ---------------------------------------------------------------------------
# Utility tools (pure Python, no API calls)
# ---------------------------------------------------------------------------

@tool("word_counter")
def word_counter(text: str) -> str:
    """
    Counts words, sentences, and paragraphs in the given text.
    Use this to verify article length targets are met.
    """
    words = len(text.split())
    sentences = len(re.findall(r'[.!?]+', text))
    paragraphs = len([p for p in text.split('\n\n') if p.strip()])
    avg_sentence_len = round(words / max(sentences, 1), 1)

    return (
        f"Word count: {words}\n"
        f"Sentences: {sentences}\n"
        f"Paragraphs: {paragraphs}\n"
        f"Avg sentence length: {avg_sentence_len} words\n"
        f"Estimated read time: {round(words / 200, 1)} minutes"
    )


@tool("keyword_density_checker")
def keyword_density_checker(text: str, keywords: str) -> str:
    """
    Calculates keyword density for SEO analysis.
    Input: text to analyze, comma-separated keywords.
    Returns density % for each keyword (target: 1-3% for primary keyword).
    """
    keyword_list = [k.strip().lower() for k in keywords.split(',')]
    words = text.lower().split()
    total_words = len(words)
    results = []

    for keyword in keyword_list:
        kw_words = keyword.split()
        if len(kw_words) == 1:
            count = words.count(keyword)
        else:
            # Multi-word phrase matching
            count = text.lower().count(keyword)

        density = round((count / max(total_words, 1)) * 100, 2)
        status = "✅ Good" if 1 <= density <= 3 else ("⚠️ Low" if density < 1 else "❌ Too high")
        results.append(f"  '{keyword}': {count}x ({density}%) {status}")

    return f"Keyword Density Analysis ({total_words} words):\n" + "\n".join(results)


@tool("seo_title_optimizer")
def seo_title_optimizer(title: str, primary_keyword: str) -> str:
    """
    Analyzes an article title for SEO effectiveness.
    Checks: keyword presence, length (50-60 chars ideal), power words, numbers.
    Returns score and suggestions.
    """
    score = 0
    feedback = []

    # Keyword check
    if primary_keyword.lower() in title.lower():
        score += 30
        feedback.append("✅ Primary keyword present in title")
    else:
        feedback.append(f"❌ Add '{primary_keyword}' to title")

    # Length check
    char_count = len(title)
    if 50 <= char_count <= 60:
        score += 25
        feedback.append(f"✅ Title length ideal ({char_count} chars)")
    elif 40 <= char_count < 50 or 60 < char_count <= 70:
        score += 15
        feedback.append(f"⚠️ Title length ok ({char_count} chars, ideal: 50-60)")
    else:
        feedback.append(f"❌ Title too {'long' if char_count > 70 else 'short'} ({char_count} chars)")

    # Power words
    power_words = ['ultimate', 'complete', 'guide', 'best', 'top', 'how', 'why',
                   'what', 'proven', 'expert', 'essential', 'definitive']
    found_power = [w for w in power_words if w in title.lower()]
    if found_power:
        score += 20
        feedback.append(f"✅ Power words found: {', '.join(found_power)}")
    else:
        feedback.append("💡 Consider adding power words (Ultimate, Complete, Guide, etc.)")

    # Numbers
    if any(char.isdigit() for char in title):
        score += 25
        feedback.append("✅ Contains number (increases CTR)")
    else:
        feedback.append("💡 Consider adding a number (e.g., '5 Ways to...')")

    return f"SEO Title Score: {score}/100\n\n" + "\n".join(feedback)
