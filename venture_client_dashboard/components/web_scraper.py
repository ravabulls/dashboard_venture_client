"""
web_scraper.py

Responsibilities:
1. Scrape startup website URL and return clean text (max 3000 words)
2. Search DuckDuckGo for recent news/articles about the startup
3. Combine sources into a structured context string for the AI agent
4. Always return something usable — never raise exceptions to caller

Data flow:
  URL input → scrape_website() → clean text
  Startup name → search_news() → news snippets
  Both → build_context() → formatted string for AI prompt
"""

import requests
from bs4 import BeautifulSoup
import re

SCRAPE_TIMEOUT = 10
MAX_WORDS = 3000
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36"
}

def scrape_website(url: str) -> dict:
    """
    Attempts to scrape the startup's website.

    Returns:
        {
            "success": bool,
            "text": str,          # cleaned text content, max 3000 words
            "source": str,        # "website: {url}" or "failed"
            "error": str | None   # error message if failed
        }
    """
    if not url or not url.startswith("http"):
        return {"success": False, "text": "", "source": "failed",
                "error": "No valid URL provided"}
    try:
        response = requests.get(url, headers=HEADERS, timeout=SCRAPE_TIMEOUT)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        # Remove noise elements
        for tag in soup(["script", "style", "nav", "footer", "header",
                          "aside", "form", "iframe", "noscript"]):
            tag.decompose()
        # Extract text
        raw_text = soup.get_text(separator=" ", strip=True)
        # Clean: collapse whitespace, remove non-ASCII noise
        clean = re.sub(r"\s+", " ", raw_text).strip()
        clean = re.sub(r"[^\x00-\x7F]+", " ", clean)
        # Limit to 3000 words
        words = clean.split()[:MAX_WORDS]
        final = " ".join(words)
        return {
            "success": True,
            "text": final,
            "source": f"scraped from website: {url}",
            "error": None
        }
    except requests.exceptions.Timeout:
        return {"success": False, "text": "", "source": "failed",
                "error": f"Website timed out after {SCRAPE_TIMEOUT}s"}
    except requests.exceptions.HTTPError as e:
        return {"success": False, "text": "", "source": "failed",
                "error": f"HTTP error: {e}"}
    except Exception as e:
        return {"success": False, "text": "", "source": "failed",
                "error": f"Scraping failed: {str(e)}"}


def search_news(startup_name: str) -> dict:
    """
    Searches DuckDuckGo for recent news about the startup.
    Uses the ddgs library (no API key required).

    Returns:
        {
            "success": bool,
            "snippets": list[str],   # list of title + body snippets
            "source": str,
            "error": str | None
        }
    """
    try:
        from duckduckgo_search import DDGS
        query = f'"{startup_name}" startup funding technology'
        results = DDGS().text(query, max_results=5)
        snippets = []
        for r in results:
            snippet = f"[{r.get('title', '')}] {r.get('body', '')}"
            snippets.append(snippet[:500])
        return {
            "success": True,
            "snippets": snippets,
            "source": "DuckDuckGo web search",
            "error": None
        }
    except Exception as e:
        return {
            "success": False,
            "snippets": [],
            "source": "search failed",
            "error": f"Search failed: {str(e)}"
        }


def build_context(
    user_description: str,
    website_result: dict,
    news_result: dict,
    startup_name: str
) -> dict:
    """
    Combines all data sources into a structured context for the AI agent.
    Tracks which data sources were successfully retrieved.

    Returns:
        {
            "context_text": str,   # formatted string for AI prompt
            "sources_used": list,  # list of source names that contributed
            "data_quality": str,   # "high" | "medium" | "low"
            "warnings": list       # list of warning messages for UI display
        }
    """
    sections = []
    sources_used = []
    warnings = []

    # Source 1: User-provided description (always available)
    if user_description and len(user_description.strip()) > 50:
        sections.append(
            f"=== USER-PROVIDED DESCRIPTION ===\n{user_description.strip()}"
        )
        sources_used.append("user-provided description")
    else:
        warnings.append(
            "User description is very short. AI scoring accuracy will be limited."
        )

    # Source 2: Website scrape
    if website_result["success"] and len(website_result["text"]) > 100:
        sections.append(
            f"=== WEBSITE CONTENT (scraped from {website_result['source']}) ===\n"
            f"{website_result['text']}"
        )
        sources_used.append(website_result["source"])
    else:
        warnings.append(
            f"Website scraping failed: {website_result.get('error', 'unknown error')}. "
            "Scoring based on user description only."
        )

    # Source 3: News search
    if news_result["success"] and news_result["snippets"]:
        news_text = "\n".join(news_result["snippets"])
        sections.append(
            f"=== RECENT NEWS & SEARCH RESULTS (from {news_result['source']}) ===\n"
            f"{news_text}"
        )
        sources_used.append(news_result["source"])
    else:
        warnings.append(
            f"Web search failed: {news_result.get('error', 'unknown error')}. "
            "No external validation data available."
        )

    context_text = f"\n\n{'='*60}\n\n".join(sections)
    if not context_text:
        context_text = (
            f"STARTUP: {startup_name}\n"
            "WARNING: No data could be retrieved. "
            "All scores will be 3/5 with low confidence due to insufficient data."
        )
        warnings.append(
            "CRITICAL: No data sources available. "
            "Evaluation cannot be completed reliably."
        )

    # Data quality assessment
    n_sources = len(sources_used)
    if n_sources >= 3:
        quality = "high"
    elif n_sources == 2:
        quality = "medium"
    else:
        quality = "low"

    return {
        "context_text": context_text,
        "sources_used": sources_used,
        "data_quality": quality,
        "warnings": warnings
    }
