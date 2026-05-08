# VENTURE CLIENT STARTUP EVALUATION DASHBOARD
## Complete Build Specification for Claude Code
### Version 1.0 | Prepared for: Ravi Chaudhary | Target: tesa SE Venture Client Unit

---

## SECTION 0: BEFORE YOU BUILD — READ THIS FIRST

This document is a complete, self-contained specification. Build every feature
described. Do not skip sections. Do not simplify. Do not use placeholder text.
Every module, function, chart, and UI element described here must be built exactly.

### The Goal
A professional Streamlit web application that a Venture Client analyst at a large
corporation (tesa SE) can use to evaluate, score, compare, and present startups
to internal stakeholders. The tool must replace manual spreadsheets and
PowerPoint slides. It must feel like a real professional product, not a demo.

### Theoretical Framework
This dashboard is built on the Venture Clienting methodology from the book
"Venture Clienting" by Gutmann, Greiss & Hüttenhein (2024). The scoring
framework maps directly to their process:
- Chapter 7 defines the Assess phase: Qualifying → Matchmaking → Selecting
- The 3Ts (Team, Traction, Technology) are the Matchmaking criteria
- The six dimensions (Desirability, Feasibility, Viability, Compatibility,
  Capability, Contextuality) are the Selecting criteria from Figure 7.7/7.8
- KPIs are from Table 9.1

Every score produced by the AI must cite this framework. No improvisation.

---

## SECTION 1: PROJECT STRUCTURE

Create exactly this folder structure. No extra files. No missing files.

```
venture_client_dashboard/
│
├── app.py                          # Main Streamlit entry point
│
├── components/
│   ├── __init__.py
│   ├── ai_agent.py                 # AI scoring agent (all models)
│   ├── web_scraper.py              # URL scraping + search
│   ├── scoring.py                  # Qualifying + composite score logic
│   ├── charts.py                   # All Plotly visualizations
│   ├── pdf_export.py               # One-page PDF report generator
│   ├── sanctity.py                 # Pre-submission sanity checks
│   └── session.py                  # st.session_state management
│
├── data/
│   ├── demo_startups.json          # 3 pre-loaded demo startups
│   └── tesa_profile.json           # tesa strategic context for AI
│
├── assets/
│   └── logo_placeholder.png        # Simple tesa-style header logo (generate a simple SVG)
│
├── requirements.txt
├── .streamlit/
│   └── config.toml                 # Dark theme config
└── README.md
```

---

## SECTION 2: DEPENDENCIES

### requirements.txt — write exactly this:
```
streamlit==1.32.0
plotly==5.20.0
pandas==2.2.0
requests==2.31.0
beautifulsoup4==4.12.3
fpdf2==2.7.9
Pillow==10.2.0
openai==1.12.0
anthropic==0.18.1
google-generativeai==0.4.1
mistralai==0.1.8
ddgs==0.1.0
kaleido==0.2.1
```

### .streamlit/config.toml — write exactly this:
```toml
[theme]
base = "dark"
primaryColor = "#2ECC71"
backgroundColor = "#0F1117"
secondaryBackgroundColor = "#1C2333"
textColor = "#FAFAFA"
font = "sans serif"

[server]
maxUploadSize = 10
```

---

## SECTION 3: DATA FILES

### data/tesa_profile.json
This file is the AI agent's permanent knowledge about tesa. It never changes
based on user input. Write it exactly as follows:

```json
{
  "company": "tesa SE",
  "parent": "Beiersdorf AG",
  "hq": "Norderstedt, Hamburg, Germany",
  "employees": 5100,
  "revenue_eur_bn": 1.7,
  "core_business": "Adhesive tape solutions and self-adhesive system solutions for industry and consumers",
  "strategic_priorities": {
    "automotive": [
      "EV battery pack bonding and sealing",
      "Thermal interface management in battery modules",
      "Lightweight structural bonding for body-in-white",
      "Wire harness fixation and protection",
      "Surface protection during manufacturing"
    ],
    "electronics": [
      "Display module assembly and bonding",
      "EMI shielding and grounding solutions",
      "Miniaturization bonding for compact devices",
      "Semiconductor wafer processing tapes",
      "Thermal management in consumer electronics"
    ],
    "consumer_home": [
      "Easy-removal and damage-free mounting solutions",
      "Sustainable and bio-based adhesive products",
      "High-performance double-sided tapes for DIY",
      "Weather-resistant outdoor bonding solutions"
    ],
    "medical": [
      "Skin-friendly breathable medical tapes",
      "Wearable device attachment solutions",
      "Wound care and dressing fixation",
      "High-adhesion tapes for medical device assembly"
    ],
    "industrial": [
      "High-performance specialty tapes for demanding environments",
      "Process masking solutions for painting and coating",
      "Splicing and packaging automation tapes",
      "Pipe and cable bundling solutions"
    ],
    "sustainability": [
      "Bio-based and renewable raw material adhesives",
      "Recyclable and solvent-free adhesive systems",
      "Carbon footprint reduction across product lifecycle",
      "Circular economy material recovery solutions"
    ],
    "digitalization": [
      "Industry 4.0 integration in adhesive manufacturing",
      "Digital quality control and inspection systems",
      "Smart dispensing and application robotics",
      "AI-driven process optimization in production"
    ]
  },
  "venture_client_focus": {
    "preferred_innovation_types": ["Process Innovation", "Product Innovation"],
    "preferred_startup_stage": ["Series A", "Series B"],
    "min_trl_for_pilot": 6,
    "pilot_duration_months": "4-6",
    "typical_pilot_budget_eur": "50000-200000",
    "no_go_criteria": [
      "Pre-revenue with no reference clients",
      "TRL below 5 (technology not demonstrated outside lab)",
      "Single-founder team with no domain expertise",
      "Active IP disputes or unclear ownership",
      "GDPR or export control issues unresolved",
      "Competing with tesa core product lines",
      "Requires equity investment as condition of pilot"
    ]
  },
  "venture_client_scoring_framework": "Gutmann, Greiss & Hüttenhein (2024), Venture Clienting, Kogan Page. Chapter 7: Process — Assess phase. Figure 7.7: Six-dimension assessment framework. Figure 7.8: Questions per dimension."
}
```

### data/demo_startups.json
Three pre-loaded realistic startups covering all three recommendation zones:

```json
[
  {
    "id": "demo_001",
    "name": "BondAI",
    "website": "https://bondai-tech.example.com",
    "founded_year": 2021,
    "hq_location": "Germany",
    "funding_stage": "Series A",
    "total_raised_eur": 4200000,
    "burn_rate_eur": 180000,
    "last_funding_date": "2023-09",
    "arr_range": "€100K–1M",
    "employees": 28,
    "reference_clients": true,
    "reference_client_count": 3,
    "lead_investors": "Preprocess Ventures, Munich Founders Fund",
    "tesa_business_unit": "Automotive",
    "innovation_type": "Process Innovation",
    "urgency": "High — within 6 months",
    "business_impact_eur": 1200000,
    "problem_statement": "tesa's EV battery pack assembly line requires real-time optimization of adhesive application parameters. Current process relies on manual inspection and periodic offline quality checks, leading to 4-6% rework rate and 2-day quality feedback loops.",
    "description": "BondAI develops an AI-driven adhesive process optimization platform that uses computer vision and machine learning to monitor and optimize adhesive application in real-time. Their system integrates with existing manufacturing equipment via standard OPC-UA interfaces and has been deployed at two Tier-1 automotive suppliers in Bavaria. The platform reduces adhesive waste by 18% and brings quality feedback from 48 hours to under 2 minutes. Founded by Dr. Elena Müller (10 years BMW manufacturing R&D) and Kai Hoffmann (ML engineer, former Siemens AI). Currently deployed at ZF Friedrichshafen and Brose Group.",
    "scores": {
      "qualifying": {"legal_entity": true, "location": "green", "funding": "green", "reference_clients": true, "problem_solution_fit": "green"},
      "team": {"score": 4, "source": "from startup description", "confidence": "high", "reasoning": "Dr. Müller brings 10 years of BMW manufacturing R&D directly relevant to tesa's automotive process challenges, supported by a strong ML co-founder."},
      "traction": {"score": 4, "source": "from startup description", "confidence": "high", "reasoning": "Two named Tier-1 automotive deployments (ZF Friedrichshafen, Brose) provide credible market validation in the exact segment tesa targets."},
      "technology": {"score": 5, "source": "from startup description", "confidence": "high", "reasoning": "OPC-UA integration ensures compatibility with tesa's existing manufacturing infrastructure, and real-time feedback capability directly addresses the identified pain point."},
      "desirability": {"score": 4, "source": "from startup description + tesa profile", "confidence": "high", "reasoning": "The 18% waste reduction and 2-minute quality feedback loop directly solve tesa's stated problem of 4-6% rework rate and 48-hour feedback cycles."},
      "feasibility": {"score": 4, "source": "from startup description", "confidence": "high", "reasoning": "Standard OPC-UA integration removes major technical barriers, though tesa's specific adhesive process parameters will require pilot calibration."},
      "viability": {"score": 4, "source": "from startup description + funding data", "confidence": "high", "reasoning": "Series A funding of €4.2M with a €180K burn rate provides approximately 23 months of runway, sufficient for a 4-6 month pilot and subsequent scaling."},
      "compatibility": {"score": 4, "source": "from tesa profile", "confidence": "medium", "reasoning": "BondAI's process optimization focus complements rather than competes with tesa's adhesive product business, creating a clear non-competing partnership dynamic."},
      "capability": {"score": 4, "source": "from startup description", "confidence": "high", "reasoning": "28-person team with proven automotive deployments demonstrates adequate capacity to support a concurrent tesa pilot without operational strain."},
      "contextuality": {"score": 4, "source": "from tesa profile + startup description", "confidence": "medium", "reasoning": "German HQ minimizes GDPR risk; OPC-UA data stays on-premise, though tesa's IT security team must validate data sovereignty for production line integration."}
    },
    "overall_score": 76,
    "recommendation": "Proceed to Pilot"
  },
  {
    "id": "demo_002",
    "name": "CircuLink",
    "website": "https://circulink.example.com",
    "founded_year": 2022,
    "hq_location": "Netherlands",
    "funding_stage": "Seed",
    "total_raised_eur": 800000,
    "burn_rate_eur": 65000,
    "last_funding_date": "2023-03",
    "arr_range": "Pre-revenue",
    "employees": 9,
    "reference_clients": false,
    "reference_client_count": 0,
    "lead_investors": "Climate-KIC, Green Founders",
    "tesa_business_unit": "Sustainability",
    "innovation_type": "Business Model Innovation",
    "urgency": "Exploratory",
    "business_impact_eur": 3000000,
    "problem_statement": "tesa is seeking sustainable bio-based raw material suppliers for adhesive production. Current supplier landscape is fragmented and lacks verified sustainability credentials. A marketplace or platform connecting certified bio-material producers with adhesive manufacturers could reduce sourcing time and improve ESG reporting.",
    "description": "CircuLink is building a B2B marketplace connecting manufacturers with certified circular economy material suppliers. The platform uses blockchain to verify sustainability credentials of bio-based raw materials. Founded in 2022 by two supply chain consultants. Currently in beta with 12 registered suppliers. No paying customers. Raised €800K from climate tech investors. Platform is web-based and in MVP stage. No direct integration capabilities yet.",
    "scores": {
      "qualifying": {"legal_entity": true, "location": "amber", "funding": "red", "reference_clients": false, "problem_solution_fit": "amber"},
      "team": {"score": 2, "source": "from startup description", "confidence": "medium", "reasoning": "Two supply chain consultants lack deep technical expertise in adhesive chemistry or enterprise software, raising execution risk for tesa's specific requirements."},
      "traction": {"score": 1, "source": "from startup description", "confidence": "high", "reasoning": "Pre-revenue status with only 12 registered suppliers and no paying customers provides insufficient market validation for corporate pilot commitment."},
      "technology": {"score": 2, "source": "from startup description", "confidence": "high", "reasoning": "MVP stage with no integration capabilities means significant development work is required before a pilot, placing this below tesa's minimum TRL threshold of 6."},
      "desirability": {"score": 3, "source": "from tesa profile + startup description", "confidence": "medium", "reasoning": "The bio-material sourcing problem is real for tesa's sustainability goals, but CircuLink's current offering is too early-stage to deliver the specific supplier verification tesa needs."},
      "feasibility": {"score": 2, "source": "from startup description", "confidence": "high", "reasoning": "No integration capabilities and MVP-stage technology means a pilot would require 6+ months of development before any operational testing, exceeding tesa's pilot timeline."},
      "viability": {"score": 2, "source": "from funding data", "confidence": "high", "reasoning": "€800K raised with €65K monthly burn provides approximately 12 months of runway — insufficient runway for a pilot that could lead to adoption within that window."},
      "compatibility": {"score": 3, "source": "from tesa profile", "confidence": "low", "reasoning": "Interest alignment appears reasonable as both parties benefit from sustainable material sourcing, but the business model is still unproven and long-term viability is unclear."},
      "capability": {"score": 2, "source": "from startup description", "confidence": "high", "reasoning": "9-person team is too small to support a corporate pilot while simultaneously developing the platform from MVP to pilot-ready state."},
      "contextuality": {"score": 3, "source": "from startup description + tesa profile", "confidence": "medium", "reasoning": "Blockchain-based verification may face EU regulatory scrutiny; Netherlands HQ is acceptable for GDPR, but cross-border supply chain compliance requires legal review."}
    },
    "overall_score": 48,
    "recommendation": "Decline"
  },
  {
    "id": "demo_003",
    "name": "SealSense",
    "website": "https://sealsense-iot.example.com",
    "founded_year": 2020,
    "hq_location": "Germany",
    "funding_stage": "Series A",
    "total_raised_eur": 3100000,
    "burn_rate_eur": 145000,
    "last_funding_date": "2023-06",
    "arr_range": "€100K–1M",
    "employees": 22,
    "reference_clients": true,
    "reference_client_count": 2,
    "lead_investors": "DeepTech Ventures, Dortmund Startup Fund",
    "tesa_business_unit": "Industrial",
    "innovation_type": "Process Innovation",
    "urgency": "Medium — within 12 months",
    "business_impact_eur": 800000,
    "problem_statement": "tesa's industrial tape manufacturing quality control relies on batch sampling. Defective adhesive bonds are caught at end of line, creating significant rework costs. Real-time IoT monitoring of bond integrity during the production process could reduce defect escape rate.",
    "description": "SealSense produces IoT sensor systems that monitor adhesive bond quality in real-time during manufacturing. Sensors are embedded near application heads and transmit bond thickness, temperature, and pressure data to a cloud dashboard. Two deployments in German automotive parts manufacturing. Data is transmitted to AWS Cloud servers with standard encryption. System provides real-time alerts and historical trending. Series A funded in 2023. Team of 22 including 6 hardware engineers and 4 data scientists.",
    "scores": {
      "qualifying": {"legal_entity": true, "location": "green", "funding": "green", "reference_clients": true, "problem_solution_fit": "green"},
      "team": {"score": 4, "source": "from startup description", "confidence": "high", "reasoning": "6 hardware engineers and 4 data scientists provide a well-balanced team for the technical complexity of IoT sensor development and data analytics."},
      "traction": {"score": 3, "source": "from startup description", "confidence": "high", "reasoning": "Two automotive deployments confirm market validation, but the customer base is narrow and does not yet include industrial tape manufacturing — tesa's specific context."},
      "technology": {"score": 4, "source": "from startup description", "confidence": "high", "reasoning": "Real-time bond monitoring capability directly addresses tesa's batch sampling problem, though cloud data transmission to AWS raises IT security review requirements."},
      "desirability": {"score": 4, "source": "from startup description + tesa profile", "confidence": "high", "reasoning": "Real-time defect detection during adhesive application directly solves tesa's rework cost problem and aligns with their Industry 4.0 digitalization priority."},
      "feasibility": {"score": 3, "source": "from startup description + tesa profile", "confidence": "medium", "reasoning": "Hardware integration with tesa's existing production lines is technically feasible but will require physical installation downtime and compatibility testing with specific tape application equipment."},
      "viability": {"score": 4, "source": "from funding data", "confidence": "high", "reasoning": "Series A with €3.1M raised and €145K burn provides approximately 21 months of runway, comfortably covering a 4-6 month pilot and early adoption phase."},
      "compatibility": {"score": 3, "source": "from tesa profile", "confidence": "medium", "reasoning": "SealSense's manufacturing monitoring focus complements tesa's operations, but long-term interest alignment depends on whether SealSense expands into competing adhesive analytics services."},
      "capability": {"score": 3, "source": "from startup description", "confidence": "high", "reasoning": "22-person team can support a pilot, but simultaneous management of two existing deployments may limit dedicated bandwidth for tesa's specific requirements."},
      "contextuality": {"score": 2, "source": "from startup description + tesa profile", "confidence": "high", "reasoning": "AWS Cloud data transmission is a significant flag: tesa's production line data likely qualifies as sensitive manufacturing IP, and data sovereignty requirements must be resolved before pilot approval."}
    },
    "overall_score": 62,
    "recommendation": "Further Evaluation"
  }
]
```

---

## SECTION 4: COMPONENT SPECIFICATIONS

### 4.1 components/web_scraper.py

This module handles all external data retrieval. It must handle failures
gracefully — the app must never crash because a website is unreachable.

```python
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
        from ddgs import DDGS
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
```

---

### 4.2 components/ai_agent.py

This is the most critical component. It calls the selected AI model,
enforces the scoring framework, and returns structured JSON.

```python
"""
ai_agent.py

Responsibilities:
1. Support 6 AI model providers: Anthropic, OpenAI, Google, Mistral, Cohere, Ollama(local)
2. Send structured prompt combining tesa profile + problem context + startup data
3. Return strictly validated JSON with scores, sources, confidence, reasoning
4. NEVER allow hallucination: if data is insufficient, score = 3, confidence = "low"
5. Always cite which data source was used for each score
6. Perform response validation before returning to caller

The AI agent uses these exact dimensions from the Venture Clienting book:
MATCHMAKING (3Ts):
  - team: Team quality, expertise, track record (Ch.7, p.189)
  - traction: Market validation, funding profile, growth (Ch.7, p.189)
  - technology: Development stage, compatibility, USP (Ch.7, p.189)

SELECTING (6 dimensions, Figure 7.7):
  - desirability: Problem-solution fit from venture client viewpoint (Figure 7.8)
  - feasibility: Technical and operational aspects (Figure 7.8)
  - viability: Economic perspective, funding, business impact (Figure 7.8)
  - compatibility: Alignment of interests (Figure 7.8)
  - capability: Team and resources (Figure 7.8)
  - contextuality: Market and environmental dynamics, risks (Figure 7.8)

QUALIFYING (binary pass/fail, calculated separately — not scored by AI):
  - legal_entity, location, adequate_funding, reference_clients, problem_solution_fit
"""

import json
import re
import os

# ─── SYSTEM PROMPT ─────────────────────────────────────────────────────────
# This is fixed and never changes based on user input.

SYSTEM_PROMPT = """You are an expert Venture Client analyst embedded in a large
German manufacturing corporation. You evaluate startups using the Venture
Clienting methodology described in "Venture Clienting" by Gutmann, Greiss &
Hüttenhein (2024, Kogan Page).

YOUR SCORING FRAMEWORK:
You score startups on 9 dimensions across two layers:

LAYER 1 — MATCHMAKING (3Ts Assessment, Chapter 7, p.189):
1. team: Assess founding team quality, industry expertise, team composition,
   track record of past ventures.
2. traction: Assess market validation via reference customers, funding profile
   and investor quality, growth metrics, customer base diversity.
3. technology: Assess development stage (TRL), corporate compatibility,
   unique selling proposition vs incumbents.

LAYER 2 — SELECTION (Figure 7.7, Questions from Figure 7.8):
4. desirability: Does the solution meet the problem owner's specific use-case
   requirements? What unique selling points differentiate it?
5. feasibility: Is the solution technically and operationally compatible with
   the corporation's existing technology? What integration barriers exist?
6. viability: What is the business impact (revenue increase / cost reduction /
   time to market)? Is the startup sufficiently funded for pilot engagement?
7. compatibility: Are the long-term interests of startup and corporation aligned?
   How will both entities mutually benefit?
8. capability: Does the founding team have the skills and expertise needed?
   Do they have adequate resources to execute and scale?
9. contextuality: Are there external risks, regulations, IP ownership issues,
   GDPR, cybersecurity, export control compliance concerns?

SCORING RULES — YOU MUST FOLLOW THESE EXACTLY:
- Score each dimension 1–5 only. No decimals. No other numbers.
  1 = Critical concern or disqualifying issue
  2 = Significant gap requiring resolution before pilot
  3 = Acceptable / Insufficient data to score higher
  4 = Strong with minor caveats
  5 = Exceptional — clear competitive advantage
- For each score you MUST provide:
  * source: Which data source justified this score.
    Use one of: "scraped from startup website" | "user-provided description" |
    "DuckDuckGo web search" | "tesa strategic profile" | "objective funding data" |
    "multiple sources" | "insufficient data"
  * confidence: "high" | "medium" | "low"
    high = clear evidence in the data provided
    medium = inferred from partial evidence
    low = insufficient data, defaulting to 3
  * reasoning: Exactly ONE sentence. Must reference specific evidence.
    NEVER write vague reasoning like "the team seems good."
    ALWAYS write specific reasoning like "Dr. Müller's 10 years at BMW
    directly addresses tesa's automotive adhesive process requirements."

ANTI-HALLUCINATION RULES — CRITICAL:
- If you cannot find evidence for a dimension in the provided data,
  SET score = 3, confidence = "low", source = "insufficient data",
  reasoning = "Insufficient data to evaluate [dimension]; defaulting to 3/5."
- NEVER invent facts about the startup not present in the provided context.
- NEVER assume funding, team size, or customers not stated in the data.
- If website scraping failed and user description is short, lower ALL
  confidence levels to "low" or "medium".

RECOMMENDATION RULES:
- "Proceed to Pilot" ONLY if weighted_overall_score >= 65 AND
  no individual dimension scores 1 AND
  contextuality >= 2 (no disqualifying compliance risk) AND
  viability >= 3 (startup has adequate runway)
- "Further Evaluation" if weighted_overall_score 45–64 OR
  any single dimension scores 2 OR
  data quality is "low" or "medium"
- "Decline" if weighted_overall_score < 45 OR
  any qualifying criterion is a hard fail OR
  traction = 1 (no market validation whatsoever) OR
  contextuality = 1 (disqualifying compliance issue)

OUTPUT FORMAT — RETURN ONLY THIS JSON. NO PREAMBLE. NO MARKDOWN. NO EXPLANATION
OUTSIDE THE JSON. THE FIRST CHARACTER OF YOUR RESPONSE MUST BE { AND THE LAST
MUST BE }.

{
  "team": {
    "score": <int 1-5>,
    "source": "<source string>",
    "confidence": "<high|medium|low>",
    "reasoning": "<exactly one sentence with specific evidence>"
  },
  "traction": {
    "score": <int 1-5>,
    "source": "<source string>",
    "confidence": "<high|medium|low>",
    "reasoning": "<exactly one sentence with specific evidence>"
  },
  "technology": {
    "score": <int 1-5>,
    "source": "<source string>",
    "confidence": "<high|medium|low>",
    "reasoning": "<exactly one sentence with specific evidence>"
  },
  "desirability": {
    "score": <int 1-5>,
    "source": "<source string>",
    "confidence": "<high|medium|low>",
    "reasoning": "<exactly one sentence with specific evidence>"
  },
  "feasibility": {
    "score": <int 1-5>,
    "source": "<source string>",
    "confidence": "<high|medium|low>",
    "reasoning": "<exactly one sentence with specific evidence>"
  },
  "viability": {
    "score": <int 1-5>,
    "source": "<source string>",
    "confidence": "<high|medium|low>",
    "reasoning": "<exactly one sentence with specific evidence>"
  },
  "compatibility": {
    "score": <int 1-5>,
    "source": "<source string>",
    "confidence": "<high|medium|low>",
    "reasoning": "<exactly one sentence with specific evidence>"
  },
  "capability": {
    "score": <int 1-5>,
    "source": "<source string>",
    "confidence": "<high|medium|low>",
    "reasoning": "<exactly one sentence with specific evidence>"
  },
  "contextuality": {
    "score": <int 1-5>,
    "source": "<source string>",
    "confidence": "<high|medium|low>",
    "reasoning": "<exactly one sentence with specific evidence>"
  },
  "recommendation": "<Proceed to Pilot|Further Evaluation|Decline>",
  "recommendation_reason": "<one sentence summary citing key evidence>",
  "data_quality_note": "<one sentence about limitations of available data>",
  "framework_reference": "Gutmann, Greiss & Hüttenhein (2024), Venture Clienting, Kogan Page, Chapter 7"
}"""


def build_user_prompt(
    startup_name: str,
    problem_statement: str,
    innovation_type: str,
    tesa_business_unit: str,
    urgency: str,
    business_impact_eur: str,
    objective_data: dict,
    context: dict,
    tesa_profile: dict
) -> str:
    """Builds the user-turn prompt combining all context."""

    obj = objective_data
    runway = None
    if obj.get("total_raised_eur") and obj.get("burn_rate_eur") and obj["burn_rate_eur"] > 0:
        runway = round(obj["total_raised_eur"] / obj["burn_rate_eur"])

    return f"""
EVALUATION REQUEST — {startup_name.upper()}

═══════════════════════════════════════════
CORPORATE CONTEXT (tesa SE)
═══════════════════════════════════════════
Business Unit: {tesa_business_unit}
Innovation Type Sought: {innovation_type}
Urgency: {urgency}
Estimated Business Impact: €{business_impact_eur}

PROBLEM STATEMENT:
{problem_statement}

TESA STRATEGIC PRIORITIES FOR THIS UNIT:
{json.dumps(tesa_profile.get("strategic_priorities", {}).get(
    tesa_business_unit.lower().replace("/","_").replace(" ","_"), []), indent=2)}

TESA NO-GO CRITERIA:
{json.dumps(tesa_profile.get("venture_client_focus", {}).get("no_go_criteria", []), indent=2)}

═══════════════════════════════════════════
OBJECTIVE STARTUP DATA (entered by analyst — treat as verified)
═══════════════════════════════════════════
Name: {startup_name}
Founded: {obj.get("founded_year", "Unknown")}
HQ: {obj.get("hq_location", "Unknown")}
Employees: {obj.get("employees", "Unknown")}
Funding Stage: {obj.get("funding_stage", "Unknown")}
Total Raised: €{obj.get("total_raised_eur", 0):,}
Monthly Burn Rate: €{obj.get("burn_rate_eur", "Unknown")}
Estimated Runway: {runway} months if burn rate provided, else: unknown
Last Funding Date: {obj.get("last_funding_date", "Unknown")}
ARR Range: {obj.get("arr_range", "Unknown")}
Reference Clients: {"Yes — " + str(obj.get("reference_client_count", 0)) + " client(s)" if obj.get("reference_clients") else "No"}
Lead Investors: {obj.get("lead_investors", "Unknown")}

═══════════════════════════════════════════
DATA SOURCES RETRIEVED
═══════════════════════════════════════════
Sources successfully obtained: {", ".join(context.get("sources_used", ["none"]))}
Data quality assessment: {context.get("data_quality", "unknown").upper()}
Warnings: {"; ".join(context.get("warnings", ["none"]))}

═══════════════════════════════════════════
STARTUP CONTENT (from data sources above)
═══════════════════════════════════════════
{context.get("context_text", "No content retrieved.")}

═══════════════════════════════════════════
INSTRUCTION
═══════════════════════════════════════════
Evaluate {startup_name} for a Venture Clienting pilot with tesa SE's
{tesa_business_unit} business unit. Score all 9 dimensions. Follow all
scoring and anti-hallucination rules from the system prompt exactly.
Return only the JSON object. No other text.
"""


def call_model(
    model_provider: str,
    model_name: str,
    api_key: str,
    user_prompt: str
) -> dict:
    """
    Calls the selected AI model and returns raw response text.
    Supported providers: anthropic, openai, google, mistral, cohere

    Returns:
        {"success": bool, "text": str, "error": str | None}
    """
    try:
        if model_provider == "anthropic":
            import anthropic
            client = anthropic.Anthropic(api_key=api_key)
            message = client.messages.create(
                model=model_name,
                max_tokens=2000,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_prompt}]
            )
            return {"success": True, "text": message.content[0].text, "error": None}

        elif model_provider == "openai":
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=2000,
                temperature=0.1  # Low temperature = less hallucination
            )
            return {"success": True, "text": response.choices[0].message.content,
                    "error": None}

        elif model_provider == "google":
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel(
                model_name=model_name,
                system_instruction=SYSTEM_PROMPT
            )
            response = model.generate_content(user_prompt)
            return {"success": True, "text": response.text, "error": None}

        elif model_provider == "mistral":
            from mistralai import Mistral
            client = Mistral(api_key=api_key)
            response = client.chat.complete(
                model=model_name,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ]
            )
            return {"success": True,
                    "text": response.choices[0].message.content, "error": None}

        else:
            return {"success": False, "text": "",
                    "error": f"Unknown provider: {model_provider}"}

    except Exception as e:
        return {"success": False, "text": "", "error": str(e)}


def validate_and_parse_response(response_text: str) -> dict:
    """
    Parses and strictly validates the AI response JSON.

    Validation rules:
    1. Must be valid JSON
    2. All 9 dimension keys must exist
    3. Each dimension must have score (int 1-5), source (str),
       confidence (str), reasoning (str)
    4. recommendation must be one of 3 valid values
    5. framework_reference must be present

    If any rule fails, returns an error dict explaining what went wrong.

    Returns:
        {"valid": bool, "data": dict | None, "error": str | None}
    """
    REQUIRED_DIMENSIONS = [
        "team", "traction", "technology",
        "desirability", "feasibility", "viability",
        "compatibility", "capability", "contextuality"
    ]
    VALID_RECOMMENDATIONS = ["Proceed to Pilot", "Further Evaluation", "Decline"]
    VALID_CONFIDENCES = ["high", "medium", "low"]

    # Strip markdown code fences if model wrapped JSON
    text = response_text.strip()
    text = re.sub(r"^```json\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    text = text.strip()

    # Find JSON object
    start = text.find("{")
    end = text.rfind("}") + 1
    if start == -1 or end == 0:
        return {"valid": False, "data": None,
                "error": "No JSON object found in AI response."}

    try:
        data = json.loads(text[start:end])
    except json.JSONDecodeError as e:
        return {"valid": False, "data": None,
                "error": f"JSON parse error: {str(e)}"}

    # Validate each dimension
    errors = []
    for dim in REQUIRED_DIMENSIONS:
        if dim not in data:
            errors.append(f"Missing dimension: {dim}")
            continue
        d = data[dim]
        if not isinstance(d, dict):
            errors.append(f"{dim}: must be a dict")
            continue
        if "score" not in d or not isinstance(d["score"], int) or not 1 <= d["score"] <= 5:
            errors.append(f"{dim}.score: must be int 1-5")
        if "source" not in d or not isinstance(d["source"], str):
            errors.append(f"{dim}.source: must be a string")
        if "confidence" not in d or d.get("confidence") not in VALID_CONFIDENCES:
            errors.append(f"{dim}.confidence: must be high/medium/low")
        if "reasoning" not in d or not isinstance(d["reasoning"], str) or len(d["reasoning"]) < 10:
            errors.append(f"{dim}.reasoning: must be a non-empty string")

    if "recommendation" not in data or data["recommendation"] not in VALID_RECOMMENDATIONS:
        errors.append(f"recommendation must be one of: {VALID_RECOMMENDATIONS}")

    if "recommendation_reason" not in data:
        data["recommendation_reason"] = "No recommendation reason provided."

    if "framework_reference" not in data:
        data["framework_reference"] = (
            "Gutmann, Greiss & Hüttenhein (2024), Venture Clienting, Kogan Page, Chapter 7"
        )

    if errors:
        return {"valid": False, "data": data,
                "error": "Validation errors: " + "; ".join(errors)}

    return {"valid": True, "data": data, "error": None}


def evaluate_startup(
    startup_name: str,
    problem_statement: str,
    innovation_type: str,
    tesa_business_unit: str,
    urgency: str,
    business_impact_eur: str,
    objective_data: dict,
    context: dict,
    tesa_profile: dict,
    model_provider: str,
    model_name: str,
    api_key: str
) -> dict:
    """
    Master function: orchestrates the full AI evaluation pipeline.

    Returns:
        {
            "success": bool,
            "scores": dict,       # validated dimension scores
            "error": str | None,
            "raw_response": str   # for debugging
        }
    """
    # Build prompt
    prompt = build_user_prompt(
        startup_name, problem_statement, innovation_type,
        tesa_business_unit, urgency, business_impact_eur,
        objective_data, context, tesa_profile
    )

    # Call model
    response = call_model(model_provider, model_name, api_key, prompt)

    if not response["success"]:
        return {
            "success": False,
            "scores": None,
            "error": f"AI API call failed: {response['error']}",
            "raw_response": ""
        }

    # Validate response
    validation = validate_and_parse_response(response["text"])

    if not validation["valid"]:
        return {
            "success": False,
            "scores": validation["data"],  # partial data if available
            "error": f"AI response validation failed: {validation['error']}",
            "raw_response": response["text"]
        }

    return {
        "success": True,
        "scores": validation["data"],
        "error": None,
        "raw_response": response["text"]
    }
```

---

### 4.3 components/scoring.py

```python
"""
scoring.py

Calculates:
1. Qualifying checklist (binary pass/fail from objective inputs)
2. Weighted composite overall score (0-100)
3. Recommendation based on book rules

WEIGHTS (from Venture Clienting methodology):
- Qualifying: 20% (pass rate × 20)
- 3Ts average (Team + Traction + Technology): 30%
- Six dimensions average: 50%

Each dimension sub-weight within the six:
- Desirability: 20% of the six-dim weight
- Feasibility: 20%
- Viability: 20%
- Compatibility: 15%
- Capability: 15%
- Contextuality: 10%
"""

def calculate_qualifying(inputs: dict) -> dict:
    """
    Evaluates the 5 qualifying must-have criteria from Chapter 7.
    All criteria are binary (pass/fail) derived from objective inputs.

    Criteria (from book p.188):
    1. Legal entity: startup must be a legally registered entity
    2. Location: proximity/strategic relevance
    3. Adequate funding: financial stability to sustain operations
    4. Reference clients: evidence of market credibility
    5. Problem-solution fit: alignment with stated problem

    Returns dict with status (green/amber/red) per criterion,
    pass_count, and qualifying_score (0-100).
    """
    results = {}

    # 1. Legal entity
    stage = inputs.get("funding_stage", "")
    has_entity = stage not in ["", "Unknown"] and stage != "Bootstrapped" or \
                 inputs.get("total_raised_eur", 0) > 0
    results["legal_entity"] = {
        "status": "green" if has_entity else "amber",
        "label": "Legal Entity",
        "note": "Registered entity confirmed via funding data" if has_entity
                else "Could not confirm legal registration"
    }

    # 2. Location
    loc = inputs.get("hq_location", "Unknown")
    if loc in ["Germany", "Austria", "Switzerland"]:
        loc_status = "green"
        loc_note = "DACH region — optimal for collaboration and GDPR"
    elif loc in ["EU", "Netherlands", "France", "Sweden", "Finland",
                  "Denmark", "Belgium", "Spain", "Italy", "Poland"]:
        loc_status = "amber"
        loc_note = "EU location — acceptable with minor collaboration overhead"
    elif loc == "USA":
        loc_status = "amber"
        loc_note = "US location — viable but GDPR and IP repatriation require review"
    else:
        loc_status = "red"
        loc_note = "Non-EU location — significant compliance review required"
    results["location"] = {"status": loc_status, "label": "Location", "note": loc_note}

    # 3. Adequate funding
    stage = inputs.get("funding_stage", "")
    runway = None
    if inputs.get("total_raised_eur") and inputs.get("burn_rate_eur") and \
       inputs["burn_rate_eur"] > 0:
        runway = inputs["total_raised_eur"] / inputs["burn_rate_eur"]

    if stage in ["Series A", "Series B", "Series C", "Growth"]:
        funding_status = "green"
        funding_note = f"{stage} — adequate financial stability for corporate pilot"
    elif stage == "Seed":
        funding_status = "amber"
        funding_note = "Seed stage — monitor runway; typically borderline for 6-month pilot"
    elif stage in ["Pre-Seed", "Bootstrapped"]:
        funding_status = "red"
        funding_note = "Pre-Seed / Bootstrapped — financial risk for multi-month pilot"
    else:
        funding_status = "amber"
        funding_note = "Funding stage unclear"

    if runway is not None and runway < 9:
        funding_status = "red"
        funding_note = f"Only {runway:.0f} months runway — insufficient for pilot + adoption"
    results["adequate_funding"] = {
        "status": funding_status, "label": "Adequate Funding", "note": funding_note
    }

    # 4. Reference clients
    has_refs = inputs.get("reference_clients", False)
    ref_count = inputs.get("reference_client_count", 0)
    if has_refs and ref_count >= 2:
        ref_status = "green"
        ref_note = f"{ref_count} reference client(s) — market validation confirmed"
    elif has_refs and ref_count == 1:
        ref_status = "amber"
        ref_note = "1 reference client — limited validation; request contact for diligence"
    else:
        ref_status = "red"
        ref_note = "No reference clients — significant market validation gap"
    results["reference_clients"] = {
        "status": ref_status, "label": "Reference Clients", "note": ref_note
    }

    # 5. Problem-solution fit (preliminary, based on business unit alignment)
    # This is a heuristic — the AI will score this more precisely
    # Use ARR as a proxy for product maturity
    arr = inputs.get("arr_range", "Pre-revenue")
    if arr in ["€1M–10M", ">€10M"]:
        fit_status = "green"
        fit_note = "Revenue traction suggests mature product with demonstrated solution"
    elif arr == "€100K–1M":
        fit_status = "amber"
        fit_note = "Early revenue — solution exists but may need customization for tesa"
    else:
        fit_status = "red"
        fit_note = "Pre-revenue — problem-solution fit unconfirmed without reference customers"
    results["problem_solution_fit"] = {
        "status": fit_status, "label": "Problem-Solution Fit (Initial)",
        "note": fit_note
    }

    # Calculate qualifying score
    status_scores = {"green": 2, "amber": 1, "red": 0}
    max_score = 10  # 5 criteria × 2 points each
    total = sum(status_scores[v["status"]] for v in results.values())
    qualifying_score = round((total / max_score) * 100)

    pass_count = sum(1 for v in results.values() if v["status"] == "green")
    hard_fails = [k for k, v in results.items() if v["status"] == "red"]

    return {
        "criteria": results,
        "qualifying_score": qualifying_score,
        "pass_count": pass_count,
        "hard_fails": hard_fails,
        "qualifies": len(hard_fails) == 0 and pass_count >= 3
    }


def calculate_overall_score(qualifying_score: int, ai_scores: dict) -> dict:
    """
    Calculates weighted composite score.

    Weights:
    - Qualifying: 20%
    - 3Ts average: 30%
    - Six dimensions: 50% (with internal sub-weights)

    Returns:
        {
            "overall": float,       # 0-100
            "qualifying_contrib": float,
            "matchmaking_contrib": float,
            "selection_contrib": float,
            "recommendation": str,
            "breakdown": dict
        }
    """
    # 3Ts
    team_s = ai_scores.get("team", {}).get("score", 3)
    traction_s = ai_scores.get("traction", {}).get("score", 3)
    tech_s = ai_scores.get("technology", {}).get("score", 3)
    matchmaking_avg = (team_s + traction_s + tech_s) / 3
    matchmaking_normalized = ((matchmaking_avg - 1) / 4) * 100

    # Six dimensions with sub-weights
    dim_weights = {
        "desirability": 0.20,
        "feasibility": 0.20,
        "viability": 0.20,
        "compatibility": 0.15,
        "capability": 0.15,
        "contextuality": 0.10
    }
    selection_weighted = sum(
        ai_scores.get(dim, {}).get("score", 3) * weight
        for dim, weight in dim_weights.items()
    )
    selection_max = sum(5 * w for w in dim_weights.values())
    selection_normalized = ((selection_weighted - sum(1 * w for w in dim_weights.values()))
                            / (selection_max - sum(1 * w for w in dim_weights.values()))) * 100

    # Composite
    qualifying_contrib = qualifying_score * 0.20
    matchmaking_contrib = matchmaking_normalized * 0.30
    selection_contrib = selection_normalized * 0.50
    overall = qualifying_contrib + matchmaking_contrib + selection_contrib
    overall = max(0, min(100, overall))

    # Recommendation (from SYSTEM_PROMPT rules)
    contextuality_score = ai_scores.get("contextuality", {}).get("score", 3)
    viability_score = ai_scores.get("viability", {}).get("score", 3)
    traction_score = ai_scores.get("traction", {}).get("score", 3)
    any_one = any(ai_scores.get(d, {}).get("score", 3) == 1
                   for d in ai_scores if isinstance(ai_scores[d], dict) and "score" in ai_scores[d])

    if overall >= 65 and not any_one and contextuality_score >= 2 and viability_score >= 3:
        rec = "Proceed to Pilot"
        rec_color = "#2ECC71"
    elif overall < 45 or traction_score == 1 or contextuality_score == 1:
        rec = "Decline"
        rec_color = "#E74C3C"
    else:
        rec = "Further Evaluation"
        rec_color = "#F39C12"

    return {
        "overall": round(overall, 1),
        "qualifying_contrib": round(qualifying_contrib, 1),
        "matchmaking_contrib": round(matchmaking_contrib, 1),
        "selection_contrib": round(selection_contrib, 1),
        "recommendation": rec,
        "recommendation_color": rec_color,
        "breakdown": {
            "qualifying_score": qualifying_score,
            "matchmaking_avg": round(matchmaking_avg, 2),
            "selection_weighted": round(selection_weighted, 2)
        }
    }
```

---

### 4.4 components/sanctity.py

```python
"""
sanctity.py

Pre-submission sanity checks that run BEFORE calling the AI.
These protect against obvious bad inputs and alert the analyst.

Checks:
1. Problem statement length and quality
2. Data contradictions (e.g., Series C but pre-revenue)
3. Startup description length (minimum for meaningful AI scoring)
4. URL format validation
5. Financial data consistency

Returns a list of issues: each is {level: "error"|"warning", message: str}
- "error": blocks submission (must be resolved)
- "warning": shown to analyst but does not block
"""

import re

def run_sanctity_checks(inputs: dict, description: str, url: str) -> list:
    """
    Runs all sanity checks and returns list of issues.
    Empty list = all checks passed.
    """
    issues = []

    # CHECK 1: Problem statement
    problem = inputs.get("problem_statement", "").strip()
    if len(problem) < 50:
        issues.append({
            "level": "error",
            "check": "Problem Statement",
            "message": "Problem statement is too short (minimum 50 characters). "
                       "A precise problem statement is required for the AI to assess "
                       "desirability and feasibility accurately."
        })
    if len(problem) > 50 and len(problem.split()) < 15:
        issues.append({
            "level": "warning",
            "check": "Problem Statement Quality",
            "message": "Problem statement has few words. Consider adding: "
                       "the specific business challenge, current workaround, "
                       "and measurable impact (cost/time/quality)."
        })

    # CHECK 2: Startup description
    desc_words = len(description.split()) if description else 0
    if desc_words < 30:
        issues.append({
            "level": "error",
            "check": "Startup Description",
            "message": f"Description is too short ({desc_words} words). "
                       "Minimum 30 words required. Without sufficient description, "
                       "the AI cannot score dimensions reliably and will default to 3/5 "
                       "for most dimensions with low confidence."
        })
    elif desc_words < 80:
        issues.append({
            "level": "warning",
            "check": "Startup Description Length",
            "message": f"Description is short ({desc_words} words). "
                       "For higher AI scoring confidence, provide 100+ words "
                       "including team background, product details, and reference customers."
        })

    # CHECK 3: URL format
    if url and not re.match(r"^https?://[^\s]+\.[^\s]+", url):
        issues.append({
            "level": "warning",
            "check": "Website URL",
            "message": f"URL format appears invalid: '{url}'. "
                       "Website scraping will be skipped. "
                       "Ensure URL starts with http:// or https://"
        })

    # CHECK 4: Financial contradictions
    stage = inputs.get("funding_stage", "")
    arr = inputs.get("arr_range", "")
    raised = inputs.get("total_raised_eur", 0)
    burn = inputs.get("burn_rate_eur", 0)

    if stage in ["Series B", "Series C", "Growth"] and arr == "Pre-revenue":
        issues.append({
            "level": "warning",
            "check": "Financial Data Contradiction",
            "message": f"Data contradiction: {stage} company reported as pre-revenue. "
                       "Series B+ companies almost always have ARR. "
                       "Please verify funding stage and ARR data."
        })

    if stage == "Pre-Seed" and raised > 2000000:
        issues.append({
            "level": "warning",
            "check": "Financial Data Contradiction",
            "message": f"Pre-Seed stage with €{raised:,} raised is unusual. "
                       "Pre-Seed typically means < €500K. "
                       "Please verify the funding stage."
        })

    if burn > 0 and raised > 0:
        runway = raised / burn
        if runway < 3:
            issues.append({
                "level": "error",
                "check": "Critical Runway Risk",
                "message": f"Runway is only {runway:.1f} months based on entered data. "
                           "This startup cannot sustain a 4-6 month pilot. "
                           "Per tesa's Venture Client criteria, minimum runway for "
                           "pilot engagement is 9 months. Consider declining or "
                           "verifying financial data."
            })
        elif runway < 9:
            issues.append({
                "level": "warning",
                "check": "Runway Risk",
                "message": f"Runway is {runway:.1f} months. tesa's pilot duration is "
                           "4-6 months, leaving limited buffer for adoption phase. "
                           "Discuss bridge funding status with startup."
            })

    # CHECK 5: tesa no-go criteria check (heuristic)
    no_go_flags = []
    if not inputs.get("reference_clients"):
        no_go_flags.append("no reference clients")
    if stage in ["Pre-Seed"] and not inputs.get("reference_clients"):
        no_go_flags.append("pre-revenue with no reference clients")

    if no_go_flags:
        issues.append({
            "level": "warning",
            "check": "tesa No-Go Criteria",
            "message": "Potential no-go criteria detected: " + ", ".join(no_go_flags) +
                       ". Review against tesa's Venture Client no-go list before proceeding."
        })

    return issues
```

---

### 4.5 components/charts.py

```python
"""
charts.py

All Plotly visualizations. Every chart uses the dark theme palette.
No matplotlib. No seaborn. Only Plotly.

Color palette:
  Background: #0F1117
  Card bg:    #1C2333
  Green:      #2ECC71
  Amber:      #F39C12
  Red:        #E74C3C
  Blue:       #3498DB
  Text:       #FAFAFA
  Grid:       #2C3E50

All charts return plotly.graph_objects.Figure objects.
"""
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd

BG = "#0F1117"
CARD = "#1C2333"
GREEN = "#2ECC71"
AMBER = "#F39C12"
RED = "#E74C3C"
BLUE = "#3498DB"
TEXT = "#FAFAFA"
GRID = "#2C3E50"

TEAL_PALETTE = [
    "#2ECC71", "#3498DB", "#9B59B6", "#E67E22",
    "#1ABC9C", "#E74C3C", "#F39C12", "#16A085"
]


def qualifying_traffic_lights(qualifying_result: dict) -> go.Figure:
    """
    5 traffic light indicators for qualifying criteria.
    Shown as colored indicator cards in a horizontal row.
    """
    criteria = qualifying_result["criteria"]
    labels = [v["label"] for v in criteria.values()]
    statuses = [v["status"] for v in criteria.values()]
    notes = [v["note"] for v in criteria.values()]

    colors = {"green": GREEN, "amber": AMBER, "red": RED}
    symbols = {"green": "✓", "amber": "⚠", "red": "✗"}

    fig = go.Figure()
    for i, (label, status, note) in enumerate(zip(labels, statuses, notes)):
        fig.add_trace(go.Indicator(
            mode="number+delta",
            value={"green": 2, "amber": 1, "red": 0}[status],
            title={"text": f"<b>{symbols[status]} {label}</b><br>"
                           f"<span style='font-size:10px;color:#AAAAAA'>{note[:60]}...</span>"
                           if len(note) > 60 else
                           f"<b>{symbols[status]} {label}</b><br>"
                           f"<span style='font-size:10px;color:#AAAAAA'>{note}</span>",
                   "font": {"size": 13, "color": TEXT}},
            number={"font": {"size": 1}, "valueformat": ""},
            domain={"row": 0, "column": i}
        ))

    fig.update_layout(
        grid={"rows": 1, "columns": 5},
        height=140,
        paper_bgcolor=BG,
        plot_bgcolor=BG,
        margin=dict(t=10, b=10, l=10, r=10),
    )

    # Add colored background shapes for each cell
    for i, status in enumerate(statuses):
        x0 = i / 5
        x1 = (i + 1) / 5
        fig.add_shape(
            type="rect",
            xref="paper", yref="paper",
            x0=x0 + 0.005, x1=x1 - 0.005, y0=0.05, y1=0.95,
            fillcolor=colors[status],
            opacity=0.15,
            line=dict(color=colors[status], width=1.5)
        )

    return fig


def radar_chart(
    startups_data: list,
    dimensions: list = None,
    title: str = "Assessment Radar"
) -> go.Figure:
    """
    Radar chart for either 3Ts (3 dimensions) or 6-dimension assessment.
    Supports multi-startup overlay.

    startups_data: list of {"name": str, "scores": dict}
    dimensions: list of dimension keys to plot
    """
    if dimensions is None:
        dimensions = ["desirability", "feasibility", "viability",
                       "compatibility", "capability", "contextuality"]

    dim_labels = {
        "team": "Team", "traction": "Traction", "technology": "Technology",
        "desirability": "Desirability", "feasibility": "Feasibility",
        "viability": "Viability", "compatibility": "Compatibility",
        "capability": "Capability", "contextuality": "Contextuality"
    }

    labels = [dim_labels.get(d, d.title()) for d in dimensions]
    labels_closed = labels + [labels[0]]  # close the polygon

    fig = go.Figure()

    for i, startup in enumerate(startups_data):
        scores = [startup["scores"].get(d, {}).get("score", 3) for d in dimensions]
        scores_closed = scores + [scores[0]]

        color = TEAL_PALETTE[i % len(TEAL_PALETTE)]

        fig.add_trace(go.Scatterpolar(
            r=scores_closed,
            theta=labels_closed,
            fill="toself",
            name=startup["name"],
            line=dict(color=color, width=2),
            fillcolor=color.replace("#", "rgba(") + ",0.15)" if "#" in color else color,
            opacity=0.9
        ))

    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color=TEXT)),
        polar=dict(
            bgcolor=CARD,
            radialaxis=dict(
                visible=True, range=[0, 5],
                tickvals=[1, 2, 3, 4, 5],
                tickfont=dict(size=10, color=TEXT),
                gridcolor=GRID,
                linecolor=GRID
            ),
            angularaxis=dict(
                tickfont=dict(size=12, color=TEXT),
                gridcolor=GRID,
                linecolor=GRID
            )
        ),
        paper_bgcolor=BG,
        plot_bgcolor=BG,
        font=dict(color=TEXT),
        legend=dict(
            bgcolor=CARD, bordercolor=GRID, borderwidth=1,
            font=dict(color=TEXT)
        ),
        height=500,
        margin=dict(t=50, b=50, l=50, r=50)
    )
    return fig


def score_gauge(overall_score: float, recommendation: str,
                rec_color: str) -> go.Figure:
    """
    Dial gauge showing overall score 0-100.
    Color zones: Red 0-40, Amber 40-65, Green 65-100.
    """
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=overall_score,
        title={
            "text": f"<b>Overall Score</b><br>"
                    f"<span style='font-size:20px;color:{rec_color}'>"
                    f"{'▲ ' if recommendation == 'Proceed to Pilot' else '◆ ' if recommendation == 'Further Evaluation' else '▼ '}"
                    f"{recommendation}</span>",
            "font": {"size": 18, "color": TEXT}
        },
        number={"suffix": "/100", "font": {"size": 40, "color": TEXT}},
        gauge={
            "axis": {
                "range": [0, 100],
                "tickwidth": 1,
                "tickcolor": TEXT,
                "tickfont": {"color": TEXT}
            },
            "bar": {"color": rec_color, "thickness": 0.25},
            "bgcolor": CARD,
            "borderwidth": 2,
            "bordercolor": GRID,
            "steps": [
                {"range": [0, 40], "color": "rgba(231,76,60,0.3)"},
                {"range": [40, 65], "color": "rgba(243,156,18,0.3)"},
                {"range": [65, 100], "color": "rgba(46,204,113,0.3)"}
            ],
            "threshold": {
                "line": {"color": rec_color, "width": 4},
                "thickness": 0.75,
                "value": overall_score
            }
        }
    ))
    fig.update_layout(
        height=350,
        paper_bgcolor=BG,
        font=dict(color=TEXT),
        margin=dict(t=60, b=30, l=30, r=30)
    )
    return fig


def dimension_bar_chart(ai_scores: dict) -> go.Figure:
    """
    Horizontal bar chart showing all 9 scored dimensions vs maximum.
    Bars colored by score range.
    """
    DIMENSION_ORDER = [
        "desirability", "feasibility", "viability",
        "compatibility", "capability", "contextuality",
        "team", "traction", "technology"
    ]
    LABELS = {
        "desirability": "Desirability", "feasibility": "Feasibility",
        "viability": "Viability", "compatibility": "Compatibility",
        "capability": "Capability", "contextuality": "Contextuality",
        "team": "Team (3T)", "traction": "Traction (3T)",
        "technology": "Technology (3T)"
    }
    SECTIONS = {
        "desirability": "Selection Framework",
        "feasibility": "Selection Framework",
        "viability": "Selection Framework",
        "compatibility": "Selection Framework",
        "capability": "Selection Framework",
        "contextuality": "Selection Framework",
        "team": "3Ts Matchmaking",
        "traction": "3Ts Matchmaking",
        "technology": "3Ts Matchmaking"
    }

    dims = [d for d in DIMENSION_ORDER if d in ai_scores]
    scores = [ai_scores[d]["score"] for d in dims]
    labels = [LABELS[d] for d in dims]
    confidences = [ai_scores[d].get("confidence", "low") for d in dims]

    bar_colors = []
    for s in scores:
        if s >= 4:
            bar_colors.append(GREEN)
        elif s == 3:
            bar_colors.append(BLUE)
        elif s == 2:
            bar_colors.append(AMBER)
        else:
            bar_colors.append(RED)

    conf_symbols = {"high": "●", "medium": "◕", "low": "○"}
    label_text = [
        f"{conf_symbols.get(c, '?')} {l}  [{s}/5]"
        for l, s, c in zip(labels, scores, confidences)
    ]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=label_text,
        x=scores,
        orientation="h",
        marker=dict(color=bar_colors, line=dict(color=GRID, width=1)),
        text=[f"  {s}/5" for s in scores],
        textposition="outside",
        textfont=dict(color=TEXT, size=12),
        width=0.65
    ))

    # Max line
    fig.add_vline(x=5, line_dash="dot", line_color=GRID, line_width=1)
    fig.add_vline(x=3, line_dash="dash", line_color=AMBER, line_width=1,
                  annotation_text="Acceptable threshold",
                  annotation_font_color=AMBER)

    fig.update_layout(
        title=dict(
            text="Dimension Scores — ● high confidence  ◕ medium  ○ low",
            font=dict(size=14, color=TEXT)
        ),
        xaxis=dict(range=[0, 6], showgrid=True, gridcolor=GRID,
                   tickvals=[1,2,3,4,5], tickfont=dict(color=TEXT)),
        yaxis=dict(tickfont=dict(color=TEXT, size=11)),
        paper_bgcolor=BG,
        plot_bgcolor=BG,
        font=dict(color=TEXT),
        height=450,
        margin=dict(t=50, b=30, l=200, r=80),
        bargap=0.25
    )
    return fig


def pipeline_funnel(pipeline: list) -> go.Figure:
    """
    Shows all startups in the evaluation pipeline as a funnel
    from Longlist → Further Evaluation → Proceed to Pilot.
    """
    if not pipeline:
        return go.Figure()

    recs = [s.get("recommendation", "Further Evaluation") for s in pipeline]
    counts = {
        "All Startups": len(pipeline),
        "Further Evaluation": recs.count("Further Evaluation"),
        "Proceed to Pilot": recs.count("Proceed to Pilot")
    }

    fig = go.Figure(go.Funnel(
        y=list(counts.keys()),
        x=list(counts.values()),
        textinfo="value+percent initial",
        marker=dict(color=[BLUE, AMBER, GREEN]),
        connector=dict(line=dict(color=GRID, dash="dot", width=2))
    ))
    fig.update_layout(
        title=dict(text="Evaluation Pipeline Funnel", font=dict(size=14, color=TEXT)),
        paper_bgcolor=BG,
        plot_bgcolor=BG,
        font=dict(color=TEXT),
        height=350,
        margin=dict(t=50, b=30, l=30, r=30)
    )
    return fig


def comparison_scatter(pipeline: list) -> go.Figure:
    """
    Bubble chart comparing all startups:
    X = Viability score, Y = Desirability score, Size = Overall score
    Color = Recommendation
    """
    if len(pipeline) < 2:
        return go.Figure()

    rec_colors = {
        "Proceed to Pilot": GREEN,
        "Further Evaluation": AMBER,
        "Decline": RED
    }

    fig = go.Figure()
    for s in pipeline:
        scores = s.get("ai_scores", {})
        overall = s.get("overall_score", 50)
        rec = s.get("recommendation", "Further Evaluation")

        fig.add_trace(go.Scatter(
            x=[scores.get("viability", {}).get("score", 3)],
            y=[scores.get("desirability", {}).get("score", 3)],
            mode="markers+text",
            name=s["name"],
            text=[s["name"]],
            textposition="top center",
            marker=dict(
                size=overall / 4,  # bubble size proportional to overall score
                color=rec_colors.get(rec, BLUE),
                opacity=0.8,
                line=dict(color=TEXT, width=1)
            )
        ))

    fig.update_layout(
        title=dict(text="Startup Comparison: Desirability vs Viability",
                   font=dict(size=14, color=TEXT)),
        xaxis=dict(title="Viability Score", range=[0, 6],
                   gridcolor=GRID, tickfont=dict(color=TEXT)),
        yaxis=dict(title="Desirability Score", range=[0, 6],
                   gridcolor=GRID, tickfont=dict(color=TEXT)),
        paper_bgcolor=BG,
        plot_bgcolor=BG,
        font=dict(color=TEXT),
        height=450,
        showlegend=True,
        legend=dict(bgcolor=CARD, bordercolor=GRID)
    )
    # Add quadrant lines
    fig.add_hline(y=3, line_dash="dash", line_color=GRID)
    fig.add_vline(x=3, line_dash="dash", line_color=GRID)
    return fig


def kpi_dashboard(pipeline: list) -> dict:
    """
    Returns KPI metrics dict for display using st.metric().
    KPIs from Table 9.1 of the Venture Clienting book.
    """
    if not pipeline:
        return {}

    recs = [s.get("recommendation", "") for s in pipeline]
    return {
        "total_in_pipeline": len(pipeline),
        "proceed_count": recs.count("Proceed to Pilot"),
        "further_eval_count": recs.count("Further Evaluation"),
        "decline_count": recs.count("Decline"),
        "avg_overall_score": round(
            sum(s.get("overall_score", 0) for s in pipeline) / len(pipeline), 1
        ) if pipeline else 0,
        "conversion_rate": round(
            recs.count("Proceed to Pilot") / len(pipeline) * 100, 1
        ) if pipeline else 0,
        "avg_viability": round(
            sum(s.get("ai_scores", {}).get("viability", {}).get("score", 3)
                for s in pipeline) / len(pipeline), 2
        ) if pipeline else 0,
        "avg_desirability": round(
            sum(s.get("ai_scores", {}).get("desirability", {}).get("score", 3)
                for s in pipeline) / len(pipeline), 2
        ) if pipeline else 0
    }
```

---

### 4.6 components/pdf_export.py

```python
"""
pdf_export.py

Generates a one-page professional PDF evaluation report.
Uses fpdf2 library.

Layout (A4):
- Header: tesa Venture Client Unit logo + title
- Startup identity block
- Overall score (large colored number) + recommendation badge
- Two radar charts side by side (3Ts + 6 dimensions)
- Qualifying checklist (5 traffic lights as colored circles)
- AI dimension scores table with reasoning
- Data sources + framework reference footer
- Analyst name + date stamp
"""

from fpdf import FPDF
import plotly.graph_objects as go
import io
import tempfile
import os
from datetime import datetime


class VCReport(FPDF):
    """Custom FPDF class for Venture Client evaluation report."""

    # Brand colors (RGB)
    DARK = (15, 17, 23)
    CARD = (28, 35, 51)
    GREEN = (46, 204, 113)
    AMBER = (243, 156, 18)
    RED = (231, 76, 60)
    BLUE = (52, 152, 219)
    TEXT = (250, 250, 250)
    GREY = (150, 150, 150)
    WHITE = (255, 255, 255)

    STATUS_COLORS = {
        "green": (46, 204, 113),
        "amber": (243, 156, 18),
        "red": (231, 76, 60)
    }
    REC_COLORS = {
        "Proceed to Pilot": (46, 204, 113),
        "Further Evaluation": (243, 156, 18),
        "Decline": (231, 76, 60)
    }


def generate_pdf_report(
    startup: dict,
    qualifying_result: dict,
    overall_result: dict,
    radar_3ts_fig: go.Figure,
    radar_6d_fig: go.Figure,
    analyst_name: str = "Ravi Chaudhary"
) -> bytes:
    """
    Generates the full one-page PDF report.

    Returns PDF as bytes for st.download_button.
    """
    pdf = VCReport(orientation="P", unit="mm", format="A4")
    pdf.add_page()
    pdf.set_auto_page_break(auto=False)

    W = 210  # A4 width
    M = 12   # margin

    # ── DARK BACKGROUND ──────────────────────────────────────────────────────
    pdf.set_fill_color(*pdf.DARK)
    pdf.rect(0, 0, W, 297, "F")

    # ── HEADER ───────────────────────────────────────────────────────────────
    pdf.set_fill_color(*pdf.CARD)
    pdf.rect(0, 0, W, 22, "F")
    pdf.set_xy(M, 6)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(*pdf.GREEN)
    pdf.cell(0, 8, "tesa SE  |  Venture Client Unit  |  Startup Evaluation Report")

    date_str = datetime.now().strftime("%d %B %Y")
    pdf.set_xy(W - M - 45, 6)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(*pdf.GREY)
    pdf.cell(45, 8, f"{date_str}  |  {analyst_name}", align="R")

    # ── STARTUP IDENTITY BLOCK ────────────────────────────────────────────────
    y = 26
    pdf.set_xy(M, y)
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(*pdf.TEXT)
    pdf.cell(130, 10, startup.get("name", "Unknown Startup"))

    # Overall score box (right side)
    rec = overall_result["recommendation"]
    rec_color = pdf.REC_COLORS.get(rec, pdf.BLUE)
    score = overall_result["overall"]

    pdf.set_fill_color(*rec_color)
    pdf.rect(W - M - 50, y - 2, 50, 22, "F")
    pdf.set_xy(W - M - 50, y + 1)
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(*pdf.WHITE)
    pdf.cell(50, 10, f"{score}/100", align="C")
    pdf.set_xy(W - M - 50, y + 11)
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(50, 5, rec.upper(), align="C")

    y += 12
    pdf.set_xy(M, y)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(*pdf.GREY)
    info_parts = [
        startup.get("hq_location", ""),
        startup.get("funding_stage", ""),
        f"€{startup.get('total_raised_eur', 0):,} raised",
        startup.get("arr_range", ""),
        startup.get("tesa_business_unit", "") + " division"
    ]
    pdf.cell(130, 5, "  ·  ".join(p for p in info_parts if p))

    y += 8
    pdf.set_fill_color(*pdf.CARD)
    pdf.rect(M, y, W - 2*M, 0.3, "F")  # divider line

    y += 4

    # ── PROBLEM STATEMENT ─────────────────────────────────────────────────────
    pdf.set_xy(M, y)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(*pdf.GREEN)
    pdf.cell(0, 5, "PROBLEM STATEMENT")
    y += 5
    pdf.set_xy(M, y)
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(*pdf.TEXT)
    problem = startup.get("problem_statement", "Not specified")[:300]
    pdf.multi_cell(W - 2*M, 4, problem)
    y = pdf.get_y() + 3

    # ── QUALIFYING CHECKLIST ──────────────────────────────────────────────────
    pdf.set_xy(M, y)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(*pdf.GREEN)
    pdf.cell(0, 5, "QUALIFYING CHECKLIST")
    y += 6

    criteria = qualifying_result.get("criteria", {})
    box_w = (W - 2*M) / 5
    for i, (key, crit) in enumerate(criteria.items()):
        x = M + i * box_w
        color = pdf.STATUS_COLORS.get(crit["status"], pdf.GREY)
        symbols = {"green": "✓", "amber": "!", "red": "✗"}
        pdf.set_fill_color(*color)
        pdf.rect(x + 1, y, box_w - 2, 12, "F")
        pdf.set_xy(x + 1, y + 1)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(*pdf.WHITE)
        pdf.cell(box_w - 2, 5,
                 f"{symbols.get(crit['status'], '?')} {crit['label'][:18]}",
                 align="C")
    y += 16

    # ── AI SCORES TABLE ───────────────────────────────────────────────────────
    pdf.set_xy(M, y)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(*pdf.GREEN)
    pdf.cell(0, 5, "AI EVALUATION — 9 DIMENSIONS  (Source: Venture Clienting, Ch.7, Fig.7.7)")
    y += 6

    ai_scores = startup.get("ai_scores", {})
    DIMS = [
        ("desirability", "Desirability"), ("feasibility", "Feasibility"),
        ("viability", "Viability"), ("compatibility", "Compatibility"),
        ("capability", "Capability"), ("contextuality", "Contextuality"),
        ("team", "Team (3T)"), ("traction", "Traction (3T)"),
        ("technology", "Technology (3T)")
    ]

    for dim_key, dim_label in DIMS:
        if dim_key not in ai_scores:
            continue
        dim = ai_scores[dim_key]
        score_val = dim.get("score", 3)
        conf = dim.get("confidence", "low")
        reasoning = dim.get("reasoning", "")[:120]
        source = dim.get("source", "")[:60]

        score_color = pdf.GREEN if score_val >= 4 else \
                      pdf.BLUE if score_val == 3 else \
                      pdf.AMBER if score_val == 2 else pdf.RED
        conf_indicator = "●" if conf == "high" else "◕" if conf == "medium" else "○"

        pdf.set_fill_color(*score_color)
        pdf.rect(M, y, 8, 7, "F")
        pdf.set_xy(M + 1, y + 1)
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(*pdf.WHITE)
        pdf.cell(6, 5, str(score_val), align="C")

        pdf.set_xy(M + 10, y + 1)
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(*pdf.TEXT)
        pdf.cell(30, 3, f"{dim_label}  {conf_indicator} {conf}")

        pdf.set_xy(M + 10, y + 4)
        pdf.set_font("Helvetica", "", 7)
        pdf.set_text_color(*pdf.GREY)
        pdf.cell(W - 2*M - 10, 3, f"[{source}] {reasoning}")

        y += 8
        if y > 270:
            break

    # ── FRAMEWORK REFERENCE ───────────────────────────────────────────────────
    y = max(y + 3, 270)
    pdf.set_fill_color(*pdf.CARD)
    pdf.rect(0, y, W, 297 - y, "F")
    pdf.set_xy(M, y + 3)
    pdf.set_font("Helvetica", "", 7)
    pdf.set_text_color(*pdf.GREY)
    pdf.cell(
        0, 4,
        "Framework: Gutmann, Greiss & Hüttenhein (2024). Venture Clienting. Kogan Page. "
        "Chapter 7: Process — Assess Phase. Figures 7.7, 7.8."
    )
    pdf.set_xy(M, y + 7)
    rec_note = startup.get("ai_scores", {}).get("recommendation_reason", "")
    pdf.multi_cell(W - 2*M, 4,
                   f"Recommendation rationale: {rec_note}")

    return bytes(pdf.output())
```

---

### 4.7 components/session.py

```python
"""
session.py
Manages all st.session_state keys.
Call init_session() at the top of app.py.
"""
import streamlit as st
import json
import os


def init_session():
    """Initialize all session state keys with defaults."""
    defaults = {
        "pipeline": [],           # list of evaluated startup dicts
        "current_startup": {},    # startup being built in sidebar
        "evaluation_result": {},  # last AI evaluation result
        "qualifying_result": {},  # last qualifying check result
        "overall_result": {},     # last overall score
        "sanctity_issues": [],    # last sanctity check results
        "api_key": "",
        "model_provider": "anthropic",
        "model_name": "claude-sonnet-4-5",
        "show_raw_response": False,
        "active_tab": 0
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def load_demo_data():
    """Loads the 3 pre-built demo startups into the pipeline."""
    demo_path = os.path.join(os.path.dirname(__file__), "..", "data", "demo_startups.json")
    with open(demo_path, "r") as f:
        demos = json.load(f)

    # Convert demo format to pipeline format
    for demo in demos:
        entry = {
            "name": demo["name"],
            "website": demo.get("website", ""),
            "hq_location": demo.get("hq_location", ""),
            "funding_stage": demo.get("funding_stage", ""),
            "total_raised_eur": demo.get("total_raised_eur", 0),
            "burn_rate_eur": demo.get("burn_rate_eur", 0),
            "arr_range": demo.get("arr_range", ""),
            "employees": demo.get("employees", 0),
            "reference_clients": demo.get("reference_clients", False),
            "reference_client_count": demo.get("reference_client_count", 0),
            "lead_investors": demo.get("lead_investors", ""),
            "tesa_business_unit": demo.get("tesa_business_unit", ""),
            "innovation_type": demo.get("innovation_type", ""),
            "urgency": demo.get("urgency", ""),
            "problem_statement": demo.get("problem_statement", ""),
            "description": demo.get("description", ""),
            "ai_scores": demo.get("scores", {}),
            "overall_score": demo.get("overall_score", 50),
            "recommendation": demo.get("recommendation", "Further Evaluation"),
            "is_demo": True,
            "data_sources": ["pre-loaded demo data"]
        }
        if not any(p["name"] == entry["name"] for p in st.session_state.pipeline):
            st.session_state.pipeline.append(entry)


def add_to_pipeline(startup_dict: dict):
    """Adds or updates a startup in the pipeline."""
    existing = [i for i, s in enumerate(st.session_state.pipeline)
                if s["name"] == startup_dict["name"]]
    if existing:
        st.session_state.pipeline[existing[0]] = startup_dict
    else:
        st.session_state.pipeline.append(startup_dict)


def remove_from_pipeline(startup_name: str):
    """Removes a startup from the pipeline by name."""
    st.session_state.pipeline = [
        s for s in st.session_state.pipeline if s["name"] != startup_name
    ]


def clear_pipeline():
    """Removes all non-demo startups. Keeps demos."""
    st.session_state.pipeline = [
        s for s in st.session_state.pipeline if s.get("is_demo", False)
    ]
```

---

## SECTION 5: MAIN APP — app.py

```python
"""
app.py — Main Streamlit Application

IMPORTANT: st.set_page_config MUST be the very first Streamlit call.
Do not put any other st.* calls before it.

UI Layout:
- Wide layout
- Sidebar: AI config + inputs + actions
- Main: 3 tabs: Evaluate | Pipeline | Unit KPIs
"""

import streamlit as st
import json
import os
import traceback

# ── PAGE CONFIG — MUST BE FIRST ──────────────────────────────────────────────
st.set_page_config(
    page_title="Venture Client Dashboard | tesa SE",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── IMPORTS ───────────────────────────────────────────────────────────────────
from components.session import init_session, load_demo_data, add_to_pipeline, \
    remove_from_pipeline, clear_pipeline
from components.sanctity import run_sanctity_checks
from components.web_scraper import scrape_website, search_news, build_context
from components.ai_agent import evaluate_startup
from components.scoring import calculate_qualifying, calculate_overall_score
from components import charts, pdf_export

# ── LOAD TESA PROFILE ─────────────────────────────────────────────────────────
@st.cache_data
def load_tesa_profile():
    path = os.path.join("data", "tesa_profile.json")
    with open(path) as f:
        return json.load(f)

tesa_profile = load_tesa_profile()

# ── INIT SESSION ─────────────────────────────────────────────────────────────
init_session()

# Load demos on first run
if not st.session_state.pipeline:
    load_demo_data()

# ── CUSTOM CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Main app styling */
    .stApp { background-color: #0F1117; }
    .block-container { padding-top: 1rem; padding-bottom: 1rem; }

    /* Sidebar styling */
    [data-testid="stSidebar"] { background-color: #1C2333; }

    /* Section headers */
    .section-header {
        color: #2ECC71;
        font-size: 13px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin: 16px 0 8px 0;
        padding-bottom: 4px;
        border-bottom: 1px solid #2C3E50;
    }

    /* Score cards */
    .score-card {
        background: #1C2333;
        border-radius: 8px;
        padding: 12px;
        margin: 6px 0;
        border-left: 4px solid;
    }
    .score-card-green { border-color: #2ECC71; }
    .score-card-amber { border-color: #F39C12; }
    .score-card-red { border-color: #E74C3C; }
    .score-card-blue { border-color: #3498DB; }

    /* Recommendation badge */
    .rec-badge {
        display: inline-block;
        padding: 6px 16px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 15px;
    }

    /* Data source tag */
    .source-tag {
        background: #2C3E50;
        color: #95A5A6;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 11px;
        font-family: monospace;
    }

    /* Warning/error boxes */
    .sanctity-error {
        background: rgba(231,76,60,0.15);
        border: 1px solid #E74C3C;
        border-radius: 6px;
        padding: 10px 14px;
        margin: 6px 0;
        color: #FAFAFA;
    }
    .sanctity-warning {
        background: rgba(243,156,18,0.15);
        border: 1px solid #F39C12;
        border-radius: 6px;
        padding: 10px 14px;
        margin: 6px 0;
        color: #FAFAFA;
    }

    /* Confidence indicators */
    .conf-high { color: #2ECC71; }
    .conf-medium { color: #F39C12; }
    .conf-low { color: #E74C3C; }

    /* Pipeline table rows */
    .pipeline-row {
        background: #1C2333;
        border-radius: 6px;
        padding: 10px;
        margin: 4px 0;
    }

    /* Framework citation */
    .framework-cite {
        font-size: 11px;
        color: #7F8C8D;
        font-style: italic;
        margin-top: 8px;
    }

    /* Override Streamlit button styling */
    .stButton > button {
        border-radius: 6px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════
with st.sidebar:
    # App title
    st.markdown("## ⚡ Venture Client Dashboard")
    st.markdown("<p style='color:#7F8C8D;font-size:12px;'>tesa SE · Powered by AI</p>",
                unsafe_allow_html=True)
    st.divider()

    # ─── AI CONFIGURATION ─────────────────────────────────────────────────
    st.markdown('<div class="section-header">🤖 AI Configuration</div>',
                unsafe_allow_html=True)

    MODEL_OPTIONS = {
        "anthropic": {
            "label": "Anthropic (Claude)",
            "models": {
                "claude-sonnet-4-5": "Claude Sonnet 4.5 (Recommended)",
                "claude-haiku-4-5-20251001": "Claude Haiku 4.5 (Fast & cheap)",
                "claude-opus-4-5": "Claude Opus 4.5 (Most capable)"
            }
        },
        "openai": {
            "label": "OpenAI (GPT)",
            "models": {
                "gpt-4o": "GPT-4o (Recommended)",
                "gpt-4o-mini": "GPT-4o Mini (Fast & cheap)",
                "gpt-4-turbo": "GPT-4 Turbo"
            }
        },
        "google": {
            "label": "Google (Gemini)",
            "models": {
                "gemini-2.0-flash": "Gemini 2.0 Flash (Recommended)",
                "gemini-1.5-pro": "Gemini 1.5 Pro",
                "gemini-1.5-flash": "Gemini 1.5 Flash (Fast)"
            }
        },
        "mistral": {
            "label": "Mistral AI",
            "models": {
                "mistral-large-latest": "Mistral Large (Recommended)",
                "mistral-small-latest": "Mistral Small (Fast)"
            }
        }
    }

    provider_labels = {k: v["label"] for k, v in MODEL_OPTIONS.items()}
    selected_provider = st.selectbox(
        "AI Provider",
        options=list(MODEL_OPTIONS.keys()),
        format_func=lambda x: provider_labels[x],
        index=list(MODEL_OPTIONS.keys()).index(st.session_state.model_provider)
    )
    st.session_state.model_provider = selected_provider

    models_for_provider = MODEL_OPTIONS[selected_provider]["models"]
    selected_model = st.selectbox(
        "Model",
        options=list(models_for_provider.keys()),
        format_func=lambda x: models_for_provider[x]
    )
    st.session_state.model_name = selected_model

    api_key_input = st.text_input(
        f"API Key ({provider_labels[selected_provider]})",
        type="password",
        value=st.session_state.api_key,
        help="Your API key is stored only in this browser session. "
             "It is never sent to any server other than the AI provider directly."
    )
    st.session_state.api_key = api_key_input

    if api_key_input:
        st.success("✓ API key set", icon="🔐")
    else:
        st.info("Enter API key to enable AI evaluation. Demo data is always visible.", icon="ℹ️")

    st.markdown('<p class="framework-cite">🔒 API keys are session-only and never stored.</p>',
                unsafe_allow_html=True)

    st.divider()

    # ─── PROBLEM CONTEXT ──────────────────────────────────────────────────
    st.markdown('<div class="section-header">📋 Problem Context</div>',
                unsafe_allow_html=True)
    st.markdown('<p style="font-size:11px;color:#7F8C8D;">Define the corporate challenge '
                'before evaluating startups. This is the Discover phase output.</p>',
                unsafe_allow_html=True)

    problem_statement = st.text_area(
        "Problem Statement *",
        height=100,
        placeholder="Describe the specific business challenge tesa needs to solve. "
                    "Include: current workaround, pain, measurable impact (cost/time/quality). "
                    "Minimum 50 characters.",
        help="From Chapter 7 of Venture Clienting: 'A well-defined problem statement "
             "serves as a blueprint for future action, encapsulating technical requirements, "
             "timeline estimates, and key stakeholders.'"
    )

    innovation_type = st.radio(
        "Innovation Type Sought",
        ["Process Innovation", "Product Innovation", "Business Model Innovation"],
        help="Process Innovation = improve how tesa operates internally. "
             "Product Innovation = improve tesa's products. "
             "Business Model Innovation = new ways of creating/capturing value. "
             "(Gutmann et al., 2024, Ch.5 — Process innovation recommended as starting point)"
    )

    tesa_business_unit = st.selectbox(
        "tesa Business Unit",
        ["Automotive", "Electronics", "Consumer/Home", "Medical", "Industrial",
         "Sustainability", "Digitalization", "General"],
        help="Select the internal tesa business unit that owns this problem. "
             "This is used to align the AI's scoring with tesa's specific strategic priorities."
    )

    urgency = st.selectbox(
        "Urgency",
        ["Exploratory", "Medium — within 12 months",
         "High — within 6 months", "Critical — within 3 months"]
    )

    business_impact = st.text_input(
        "Estimated Business Impact (€)",
        placeholder="e.g. 500000",
        help="Estimated annual cost saving or revenue potential if the problem is solved."
    )

    st.divider()

    # ─── STARTUP INPUTS ───────────────────────────────────────────────────
    st.markdown('<div class="section-header">🚀 Startup Data</div>',
                unsafe_allow_html=True)

    startup_name = st.text_input("Startup Name *", placeholder="e.g. BondAI")
    startup_url = st.text_input("Website URL",
                                placeholder="https://startup.com",
                                help="The AI agent will attempt to scrape this URL for "
                                     "additional context. GDPR-safe — content is used "
                                     "only for this evaluation session.")

    col1, col2 = st.columns(2)
    with col1:
        founded_year = st.number_input("Founded Year", min_value=2000,
                                       max_value=2025, value=2021, step=1)
    with col2:
        hq_location = st.selectbox(
            "HQ Location",
            ["Germany", "Austria", "Switzerland", "Netherlands", "France",
             "Sweden", "Finland", "UK", "USA", "India", "Other EU", "Other"]
        )

    col3, col4 = st.columns(2)
    with col3:
        funding_stage = st.selectbox(
            "Funding Stage",
            ["Pre-Seed", "Seed", "Series A", "Series B", "Series C",
             "Growth", "Bootstrapped", "Unknown"]
        )
    with col4:
        total_raised = st.number_input("Total Raised (€)", min_value=0,
                                       max_value=100000000, value=0, step=100000)

    col5, col6 = st.columns(2)
    with col5:
        burn_rate = st.number_input("Monthly Burn (€)", min_value=0,
                                    max_value=5000000, value=0, step=10000)
    with col6:
        employees = st.number_input("Employees", min_value=1,
                                    max_value=10000, value=10, step=1)

    arr_range = st.selectbox(
        "Annual Recurring Revenue (ARR)",
        ["Pre-revenue", "<€100K", "€100K–1M", "€1M–10M", ">€10M"]
    )

    col7, col8 = st.columns(2)
    with col7:
        has_refs = st.checkbox("Has reference clients?", value=False)
    with col8:
        ref_count = st.number_input("# of ref. clients", min_value=0,
                                    max_value=100, value=0, step=1,
                                    disabled=not has_refs)

    lead_investors = st.text_input("Lead Investors",
                                   placeholder="e.g. Sequoia, Munich Angels")

    description = st.text_area(
        "Startup Description *",
        height=140,
        placeholder="Paste the startup's pitch, website summary, or Crunchbase description. "
                    "Include: what they do, team background, technology, customers, "
                    "and any notable achievements. Minimum 80 words for reliable AI scoring.",
        help="This is the primary input for AI scoring. The more detail you provide, "
             "the higher the scoring confidence. The AI also attempts to scrape the "
             "website URL and search for news articles to supplement this."
    )

    st.divider()

    # ─── ACTION BUTTONS ───────────────────────────────────────────────────
    st.markdown('<div class="section-header">⚡ Actions</div>',
                unsafe_allow_html=True)

    col_a, col_b = st.columns(2)
    with col_a:
        evaluate_btn = st.button("🤖 Evaluate with AI",
                                 type="primary",
                                 use_container_width=True,
                                 disabled=not st.session_state.api_key)
    with col_b:
        clear_btn = st.button("🗑 Clear Pipeline",
                              type="secondary",
                              use_container_width=True)

    if not st.session_state.api_key:
        st.caption("⚠ Add API key above to enable AI evaluation")

    st.session_state.show_raw_response = st.checkbox(
        "Show raw AI response (debug)", value=False
    )

    # ─── EVALUATION TRIGGER ───────────────────────────────────────────────
    if evaluate_btn:
        if not startup_name:
            st.error("Please enter a startup name.")
        elif not problem_statement or len(problem_statement) < 50:
            st.error("Problem statement too short (minimum 50 characters).")
        elif not description or len(description.split()) < 30:
            st.error("Description too short (minimum 30 words).")
        else:
            with st.spinner("Running sanity checks..."):
                objective_data = {
                    "founded_year": founded_year,
                    "hq_location": hq_location,
                    "funding_stage": funding_stage,
                    "total_raised_eur": total_raised,
                    "burn_rate_eur": burn_rate,
                    "arr_range": arr_range,
                    "employees": employees,
                    "reference_clients": has_refs,
                    "reference_client_count": ref_count if has_refs else 0,
                    "lead_investors": lead_investors,
                    "problem_statement": problem_statement
                }

                issues = run_sanctity_checks(objective_data, description, startup_url)
                st.session_state.sanctity_issues = issues
                hard_errors = [i for i in issues if i["level"] == "error"]

                if hard_errors:
                    for issue in hard_errors:
                        st.error(f"**{issue['check']}**: {issue['message']}")
                    st.stop()

            with st.spinner("Retrieving startup data (website + news search)..."):
                website_result = scrape_website(startup_url) if startup_url else \
                                 {"success": False, "text": "", "source": "no URL", "error": "No URL provided"}
                news_result = search_news(startup_name)
                context = build_context(description, website_result, news_result, startup_name)

            with st.spinner(f"Evaluating with {MODEL_OPTIONS[selected_provider]['label']} — {models_for_provider[selected_model]}..."):
                ai_result = evaluate_startup(
                    startup_name=startup_name,
                    problem_statement=problem_statement,
                    innovation_type=innovation_type,
                    tesa_business_unit=tesa_business_unit,
                    urgency=urgency,
                    business_impact_eur=business_impact or "not specified",
                    objective_data=objective_data,
                    context=context,
                    tesa_profile=tesa_profile,
                    model_provider=selected_provider,
                    model_name=selected_model,
                    api_key=st.session_state.api_key
                )

            if not ai_result["success"]:
                st.error(f"AI evaluation failed: {ai_result['error']}")
                if st.session_state.show_raw_response:
                    st.code(ai_result.get("raw_response", ""), language="json")
            else:
                # Calculate scores
                qualifying_result = calculate_qualifying(objective_data)
                overall_result = calculate_overall_score(
                    qualifying_result["qualifying_score"],
                    ai_result["scores"]
                )

                st.session_state.evaluation_result = ai_result["scores"]
                st.session_state.qualifying_result = qualifying_result
                st.session_state.overall_result = overall_result

                # Add to pipeline
                pipeline_entry = {
                    "name": startup_name,
                    "website": startup_url,
                    "hq_location": hq_location,
                    "funding_stage": funding_stage,
                    "total_raised_eur": total_raised,
                    "burn_rate_eur": burn_rate,
                    "arr_range": arr_range,
                    "employees": employees,
                    "reference_clients": has_refs,
                    "reference_client_count": ref_count if has_refs else 0,
                    "lead_investors": lead_investors,
                    "tesa_business_unit": tesa_business_unit,
                    "innovation_type": innovation_type,
                    "urgency": urgency,
                    "problem_statement": problem_statement,
                    "description": description,
                    "ai_scores": ai_result["scores"],
                    "qualifying_result": qualifying_result,
                    "overall_score": overall_result["overall"],
                    "recommendation": overall_result["recommendation"],
                    "data_sources": context.get("sources_used", []),
                    "is_demo": False
                }
                add_to_pipeline(pipeline_entry)
                st.session_state.active_tab = 0  # Switch to Evaluate tab
                st.rerun()

    if clear_btn:
        clear_pipeline()
        st.session_state.evaluation_result = {}
        st.session_state.qualifying_result = {}
        st.session_state.overall_result = {}
        st.rerun()


# ═══════════════════════════════════════════════════════════════════════════
# MAIN PANEL — 3 TABS
# ═══════════════════════════════════════════════════════════════════════════

tab1, tab2, tab3 = st.tabs(["📊 Evaluate", "🗂 Pipeline", "📈 Unit KPIs"])

# ─────────────────────────────────────────────────────────────────────────────
# TAB 1: EVALUATE
# ─────────────────────────────────────────────────────────────────────────────
with tab1:
    # Show sanctity warnings
    if st.session_state.get("sanctity_issues"):
        warnings = [i for i in st.session_state.sanctity_issues
                    if i["level"] == "warning"]
        if warnings:
            with st.expander(f"⚠ {len(warnings)} warning(s) from sanity check", expanded=False):
                for w in warnings:
                    st.markdown(
                        f'<div class="sanctity-warning"><b>{w["check"]}:</b> '
                        f'{w["message"]}</div>',
                        unsafe_allow_html=True
                    )

    # Show current evaluation or most recent pipeline startup
    pipeline = st.session_state.pipeline
    eval_scores = st.session_state.get("evaluation_result", {})
    qualifying = st.session_state.get("qualifying_result", {})
    overall = st.session_state.get("overall_result", {})

    # If no evaluation yet, show most recent pipeline item
    if not eval_scores and pipeline:
        latest = pipeline[-1]
        eval_scores = latest.get("ai_scores", {})
        qualifying = latest.get("qualifying_result", {})
        # Recalculate overall if needed
        if qualifying and eval_scores:
            overall = calculate_overall_score(
                qualifying.get("qualifying_score", 60), eval_scores
            )

    if not eval_scores:
        # Welcome screen
        st.markdown("""
        ## Welcome to the Venture Client Evaluation Dashboard

        This tool evaluates startups using the **Venture Clienting methodology**
        (Gutmann, Greiss & Hüttenhein, 2024, Kogan Page) — the same framework used
        by leading Venture Client units at BMW, Bosch, and BSH.

        ### How to use:
        1. **Configure AI** — Add your API key in the sidebar (session-only, never stored)
        2. **Define the problem** — Describe the corporate challenge in the sidebar
        3. **Enter startup data** — Fill in objective facts and paste a description
        4. **Click Evaluate** — AI scores all 9 dimensions with cited reasoning
        5. **Add more startups** — Compare side by side in the Pipeline tab

        ### Three demo startups are pre-loaded:
        - **BondAI** → Proceed to Pilot (Score: 76)
        - **SealSense** → Further Evaluation (Score: 62)
        - **CircuLink** → Decline (Score: 48)

        Click the Pipeline tab to explore them, or enter a new startup in the sidebar.

        ---
        *Framework: Gutmann, Greiss & Hüttenhein (2024). Venture Clienting.
        Kogan Page. Chapter 7: Assess Phase — Figure 7.7, 7.8.*
        """)
        # Show demo radars
        demo_startups = [s for s in pipeline if s.get("is_demo")]
        if demo_startups:
            st.subheader("Demo Startup Overview")
            radar_data = [{"name": s["name"], "scores": s["ai_scores"]} for s in demo_startups]
            st.plotly_chart(
                charts.radar_chart(radar_data, title="Demo Startups — 6-Dimension Assessment"),
                use_container_width=True
            )

    else:
        # Get current startup name from pipeline
        current_name = pipeline[-1]["name"] if pipeline else "Unknown"

        # Title row
        col_title, col_rec = st.columns([3, 1])
        with col_title:
            st.markdown(f"## Evaluation: {current_name}")
            if pipeline:
                src = pipeline[-1].get("data_sources", [])
                st.markdown(
                    f'<span class="source-tag">Data sources: '
                    f'{" · ".join(src) if src else "user description only"}</span>',
                    unsafe_allow_html=True
                )
        with col_rec:
            rec = overall.get("recommendation", "Further Evaluation")
            rec_color = overall.get("recommendation_color", "#F39C12")
            st.markdown(
                f'<div style="text-align:right;margin-top:16px;">'
                f'<span class="rec-badge" style="background:{rec_color};color:white;">'
                f'{rec}</span></div>',
                unsafe_allow_html=True
            )

        st.divider()

        # ─── ROW 1: Gauge + Qualifying ─────────────────────────────────────
        col_gauge, col_qual = st.columns([1, 2])
        with col_gauge:
            st.subheader("Overall Score")
            gauge_fig = charts.score_gauge(
                overall.get("overall", 50),
                overall.get("recommendation", "Further Evaluation"),
                overall.get("recommendation_color", "#F39C12")
            )
            st.plotly_chart(gauge_fig, use_container_width=True)

            # Score breakdown
            st.markdown("**Score Breakdown:**")
            st.caption(
                f"Qualifying: {qualifying.get('qualifying_score',0)}/100 "
                f"(weight: 20%) → {overall.get('qualifying_contrib',0):.1f} pts"
            )
            st.caption(
                f"3Ts Matchmaking: avg {overall.get('breakdown',{}).get('matchmaking_avg',0):.2f}/5 "
                f"(weight: 30%) → {overall.get('matchmaking_contrib',0):.1f} pts"
            )
            st.caption(
                f"Six Dimensions: weighted {overall.get('breakdown',{}).get('selection_weighted',0):.2f} "
                f"(weight: 50%) → {overall.get('selection_contrib',0):.1f} pts"
            )

        with col_qual:
            st.subheader("Qualifying Checklist")
            st.markdown('<p class="framework-cite">Must-have criteria before pilot engagement '
                        '— Venture Clienting Ch.7, p.188</p>', unsafe_allow_html=True)
            if qualifying.get("criteria"):
                qual_fig = charts.qualifying_traffic_lights(qualifying)
                st.plotly_chart(qual_fig, use_container_width=True)

                hard_fails = qualifying.get("hard_fails", [])
                if hard_fails:
                    st.error(f"⚠ Hard fails detected: {', '.join(hard_fails)} "
                             "— address before pilot approval")
                else:
                    pass_ct = qualifying.get("pass_count", 0)
                    st.success(f"✓ {pass_ct}/5 criteria passed")

        st.divider()

        # ─── ROW 2: Two Radars ─────────────────────────────────────────────
        col_r1, col_r2 = st.columns(2)
        current_startup_data = pipeline[-1] if pipeline else {}

        with col_r1:
            st.subheader("3Ts Matchmaking")
            st.markdown('<p class="framework-cite">Team · Traction · Technology '
                        '— Venture Clienting Ch.7, p.189</p>', unsafe_allow_html=True)
            radar_3ts = charts.radar_chart(
                [{"name": current_name, "scores": eval_scores}],
                dimensions=["team", "traction", "technology"],
                title="3Ts Matchmaking Assessment"
            )
            st.plotly_chart(radar_3ts, use_container_width=True)

        with col_r2:
            st.subheader("Six-Dimension Selection")
            st.markdown('<p class="framework-cite">Figure 7.7 — Gutmann, Greiss & '
                        'Hüttenhein (2024)</p>', unsafe_allow_html=True)
            radar_6d = charts.radar_chart(
                [{"name": current_name, "scores": eval_scores}],
                dimensions=["desirability", "feasibility", "viability",
                             "compatibility", "capability", "contextuality"],
                title="Six-Dimension Selection Framework"
            )
            st.plotly_chart(radar_6d, use_container_width=True)

        st.divider()

        # ─── ROW 3: Bar Chart + AI Reasoning ──────────────────────────────
        col_bar, col_reason = st.columns([1, 1])

        with col_bar:
            st.subheader("Dimension Breakdown")
            bar_fig = charts.dimension_bar_chart(eval_scores)
            st.plotly_chart(bar_fig, use_container_width=True)

        with col_reason:
            st.subheader("AI Reasoning & Sources")
            st.markdown('<p class="framework-cite">Each score shows: evidence source, '
                        'confidence level, and specific reasoning. '
                        'Override any score if analyst judgment differs.</p>',
                        unsafe_allow_html=True)

            DIMS_DISPLAY = [
                ("desirability", "Desirability", "Selection"),
                ("feasibility", "Feasibility", "Selection"),
                ("viability", "Viability", "Selection"),
                ("compatibility", "Compatibility", "Selection"),
                ("capability", "Capability", "Selection"),
                ("contextuality", "Contextuality", "Selection"),
                ("team", "Team", "3Ts"),
                ("traction", "Traction", "3Ts"),
                ("technology", "Technology", "3Ts")
            ]
            SCORE_COLORS = {5: "green", 4: "green", 3: "blue", 2: "amber", 1: "red"}
            CONF_HTML = {
                "high": '<span class="conf-high">● high</span>',
                "medium": '<span class="conf-medium">◕ medium</span>',
                "low": '<span class="conf-low">○ low</span>'
            }

            for dim_key, dim_label, section in DIMS_DISPLAY:
                if dim_key not in eval_scores:
                    continue
                dim = eval_scores[dim_key]
                score = dim.get("score", 3)
                source = dim.get("source", "unknown")
                conf = dim.get("confidence", "low")
                reasoning = dim.get("reasoning", "No reasoning provided.")
                color_cls = SCORE_COLORS.get(score, "blue")

                # Override button
                new_score = st.number_input(
                    f"{section} · {dim_label}",
                    min_value=1, max_value=5, value=score, step=1,
                    key=f"override_{dim_key}",
                    help=f"Source: {source}\nReasoning: {reasoning}"
                )
                if new_score != score:
                    # Update score in session
                    if st.session_state.evaluation_result:
                        st.session_state.evaluation_result[dim_key]["score"] = new_score
                        st.session_state.evaluation_result[dim_key]["source"] += \
                            " [ANALYST OVERRIDE]"

                st.markdown(
                    f'<div class="score-card score-card-{color_cls}">'
                    f'<span class="source-tag">{source}</span>  '
                    f'{CONF_HTML.get(conf, conf)}<br>'
                    f'<small>{reasoning}</small>'
                    f'</div>',
                    unsafe_allow_html=True
                )

        # Framework citation
        if eval_scores.get("framework_reference"):
            st.markdown(
                f'<p class="framework-cite">📚 {eval_scores["framework_reference"]}</p>',
                unsafe_allow_html=True
            )

        # Debug: raw response
        if st.session_state.show_raw_response and pipeline:
            with st.expander("🔍 Raw AI Response (Debug)"):
                st.code(json.dumps(eval_scores, indent=2), language="json")

        st.divider()

        # ─── PDF EXPORT ────────────────────────────────────────────────────
        st.subheader("Export Report")
        col_pdf, col_info = st.columns([1, 2])

        with col_pdf:
            if st.button("📄 Generate PDF Report", type="primary"):
                if pipeline:
                    latest = pipeline[-1]
                    # Generate radar images for PDF
                    try:
                        import io
                        radar_3ts_bytes = radar_3ts.to_image(format="png", width=400, height=350)
                        radar_6d_bytes = radar_6d.to_image(format="png", width=400, height=350)
                        pdf_bytes = pdf_export.generate_pdf_report(
                            startup=latest,
                            qualifying_result=qualifying,
                            overall_result=overall,
                            radar_3ts_fig=radar_3ts,
                            radar_6d_fig=radar_6d,
                            analyst_name="Ravi Chaudhary"
                        )
                        st.download_button(
                            label="⬇ Download PDF",
                            data=pdf_bytes,
                            file_name=f"VC_Evaluation_{current_name.replace(' ','_')}.pdf",
                            mime="application/pdf"
                        )
                    except Exception as e:
                        st.error(f"PDF generation failed: {e}")

        with col_info:
            st.markdown(
                "The PDF report contains:\n"
                "- Startup identity + problem statement\n"
                "- Overall score + recommendation badge\n"
                "- Qualifying checklist (5 traffic lights)\n"
                "- All 9 AI scores with reasoning and sources\n"
                "- Framework reference (Venture Clienting, Ch.7)\n"
                "- Analyst name + date stamp\n"
                "*Ready for internal venture board presentation.*"
            )


# ─────────────────────────────────────────────────────────────────────────────
# TAB 2: PIPELINE
# ─────────────────────────────────────────────────────────────────────────────
with tab2:
    st.subheader(f"Evaluation Pipeline — {len(pipeline)} startup(s)")
    st.markdown('<p class="framework-cite">Pipeline management based on the '
                'Discover → Assess funnel. '
                'Source: Venture Clienting Ch.7, Figure 7.5 & 7.6.</p>',
                unsafe_allow_html=True)

    if not pipeline:
        st.info("No startups in pipeline yet. Add startups using the sidebar.")
    else:
        # Funnel + comparison charts
        col_funnel, col_scatter = st.columns(2)
        with col_funnel:
            funnel_fig = charts.pipeline_funnel(pipeline)
            st.plotly_chart(funnel_fig, use_container_width=True)

        with col_scatter:
            if len(pipeline) >= 2:
                scatter_fig = charts.comparison_scatter(pipeline)
                st.plotly_chart(scatter_fig, use_container_width=True)
            else:
                st.info("Add more startups to see comparison scatter chart.")

        # Multi-startup radar overlay
        if len(pipeline) >= 2:
            st.subheader("Multi-Startup Radar Comparison")
            radar_all = charts.radar_chart(
                [{"name": s["name"], "scores": s["ai_scores"]} for s in pipeline],
                dimensions=["desirability", "feasibility", "viability",
                             "compatibility", "capability", "contextuality"],
                title="All Startups — Six-Dimension Overlay"
            )
            st.plotly_chart(radar_all, use_container_width=True)

        # Pipeline table
        st.subheader("Startup Summary Table")
        REC_ICONS = {
            "Proceed to Pilot": "🟢",
            "Further Evaluation": "🟡",
            "Decline": "🔴"
        }
        import pandas as pd
        table_data = []
        for s in pipeline:
            ai = s.get("ai_scores", {})
            row = {
                "Startup": ("⭐ " if s.get("is_demo") else "") + s["name"],
                "Recommendation": REC_ICONS.get(s.get("recommendation"), "⚪") +
                                   " " + s.get("recommendation", "Unknown"),
                "Overall": f"{s.get('overall_score', 0):.0f}/100",
                "Stage": s.get("funding_stage", ""),
                "HQ": s.get("hq_location", ""),
                "Desir.": ai.get("desirability", {}).get("score", "-"),
                "Feasib.": ai.get("feasibility", {}).get("score", "-"),
                "Viab.": ai.get("viability", {}).get("score", "-"),
                "Team": ai.get("team", {}).get("score", "-"),
                "Traction": ai.get("traction", {}).get("score", "-"),
                "Tech.": ai.get("technology", {}).get("score", "-"),
            }
            table_data.append(row)

        df = pd.DataFrame(table_data)
        st.dataframe(df, use_container_width=True, hide_index=True)

        # Remove individual startups
        st.subheader("Manage Pipeline")
        for s in pipeline:
            if not s.get("is_demo"):
                if st.button(f"Remove {s['name']}", key=f"remove_{s['name']}"):
                    remove_from_pipeline(s["name"])
                    st.rerun()


# ─────────────────────────────────────────────────────────────────────────────
# TAB 3: UNIT KPIs
# ─────────────────────────────────────────────────────────────────────────────
with tab3:
    st.subheader("Venture Client Unit — KPI Dashboard")
    st.markdown(
        '<p class="framework-cite">KPIs from Table 9.1: '
        '"Overview of selected KPIs for Venture Clienting" — '
        'Gutmann, Greiss & Hüttenhein (2024), Chapter 9</p>',
        unsafe_allow_html=True
    )

    kpis = charts.kpi_dashboard(pipeline)

    if not kpis:
        st.info("Add startups to see KPI metrics.")
    else:
        # KPI metric cards
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total in Pipeline", kpis["total_in_pipeline"],
                      help="Activity KPI: number of startups under evaluation")
        with col2:
            st.metric("Proceed to Pilot", kpis["proceed_count"],
                      help="Business impact KPI: startups cleared for pilot")
        with col3:
            st.metric("Avg Overall Score", f"{kpis['avg_overall_score']}/100",
                      help="Average composite score across all evaluated startups")
        with col4:
            st.metric("Pilot Conversion Rate", f"{kpis['conversion_rate']}%",
                      help="Percentage of evaluated startups cleared for pilot")

        col5, col6, col7, col8 = st.columns(4)
        with col5:
            st.metric("Further Evaluation", kpis["further_eval_count"],
                      help="Startups requiring additional diligence")
        with col6:
            st.metric("Declined", kpis["decline_count"],
                      help="Startups that did not meet qualifying criteria")
        with col7:
            st.metric("Avg Desirability", f"{kpis['avg_desirability']}/5",
                      help="Average score on problem-solution fit dimension")
        with col8:
            st.metric("Avg Viability", f"{kpis['avg_viability']}/5",
                      help="Average score on financial/business impact dimension")

        st.divider()
        st.markdown("""
        ### Understanding These KPIs

        These metrics are drawn directly from **Table 9.1** of *Venture Clienting*
        (Gutmann et al., 2024, Kogan Page, Chapter 9: Governance and Control):

        | KPI | Category | Directive Question |
        |-----|----------|--------------------|
        | Total in Pipeline | Activity | How many startups are under evaluation? |
        | Proceed to Pilot | Business Impact | How many solutions were cleared for pilot? |
        | Pilot Conversion Rate | Business Impact | What % of evaluations lead to pilots? |
        | Avg Desirability | Problem-Solution Fit | How well do solutions match corporate needs? |
        | Avg Viability | Financial Health | Are startups financially stable for engagement? |

        Industry benchmark (from the book):
        BSH Startup Kitchen reports a **40% adoption rate** from pilots — meaning
        roughly 1 in 2.5 pilots leads to scaling. A pilot conversion rate of 20–30%
        from evaluation to pilot is considered healthy for an early-stage unit.
        """)
```

---

## SECTION 6: README.md

```markdown
# Venture Client Startup Evaluation Dashboard

AI-powered startup evaluation tool for Venture Client units.
Built using the methodology from *Venture Clienting* by Gutmann, Greiss &
Hüttenhein (2024, Kogan Page).

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Supported AI Models

| Provider | Models |
|----------|--------|
| Anthropic (Claude) | Sonnet 4.5, Haiku 4.5, Opus 4.5 |
| OpenAI (GPT) | GPT-4o, GPT-4o Mini, GPT-4 Turbo |
| Google (Gemini) | Gemini 2.0 Flash, 1.5 Pro, 1.5 Flash |
| Mistral | Mistral Large, Mistral Small |

API keys are session-only. Never stored. Never logged.

## Evaluation Framework

Based on Chapter 7 of *Venture Clienting* (Figure 7.7, 7.8):

**Qualifying Checklist** (must-haves, p.188):
Legal entity · Location · Adequate funding · Reference clients · Problem-solution fit

**3Ts Matchmaking** (p.189):
Team · Traction · Technology

**Six-Dimension Selection** (Figure 7.7):
Desirability · Feasibility · Viability · Compatibility · Capability · Contextuality

**Scoring weights:**
Qualifying 20% | 3Ts 30% | Six Dimensions 50%

## Anti-Hallucination Design

The AI agent:
1. Cites the exact data source for every score (website/news/description/objective data)
2. Reports confidence level (high/medium/low) for every score
3. Defaults to 3/5 with low confidence when data is insufficient
4. Never invents facts not present in provided context
5. Framework reference is included in every output

## Data Sources (per startup evaluation)

1. User-provided description (always)
2. Scraped startup website content (if URL valid)
3. DuckDuckGo news search results (no API key needed)
4. Objective facts entered by analyst (funding, stage, ARR, etc.)
```

---

## SECTION 7: SANCTITY CHECKS SUMMARY

Before any AI call, the sanctity module checks:

| Check | Level | Condition |
|-------|-------|-----------|
| Problem statement too short | ERROR | < 50 characters |
| Description too short | ERROR | < 30 words |
| URL format invalid | WARNING | Not http(s):// |
| Series B/C + Pre-revenue | WARNING | Contradiction |
| Pre-Seed + > €2M raised | WARNING | Unusual |
| Runway < 3 months | ERROR | Cannot sustain pilot |
| Runway < 9 months | WARNING | Risky for adoption phase |
| No reference clients (Pre-Seed) | WARNING | tesa no-go criterion |

Errors block submission. Warnings display but allow proceeding.

---

## SECTION 8: BUILD SEQUENCE

Build in exactly this order to avoid import errors:

1. Create folder structure
2. Write requirements.txt and .streamlit/config.toml
3. Write data/tesa_profile.json and data/demo_startups.json
4. Write components/__init__.py (empty)
5. Write components/web_scraper.py
6. Write components/scoring.py
7. Write components/sanctity.py
8. Write components/session.py
9. Write components/charts.py
10. Write components/ai_agent.py
11. Write components/pdf_export.py
12. Write app.py
13. Write README.md

After building, run:
```bash
pip install -r requirements.txt
streamlit run app.py
```

The app should open in browser showing the welcome screen with 3 demo startups visible.

---

## SECTION 9: KNOWN CONSTRAINTS AND NOTES

1. **Web scraping**: Works on Streamlit Cloud and local. May fail on heavily
   JavaScript-rendered sites (React/Next.js). Graceful fallback to user description.

2. **DuckDuckGo search**: Free, no API key, but may be rate-limited. Graceful
   fallback if unavailable. Do not error — just note in data sources.

3. **PDF chart images**: Requires `kaleido` package for Plotly image export.
   If kaleido fails, generate PDF without chart images but with all text content.

4. **Session state**: All data is session-only. Refreshing the browser resets
   the pipeline. This is intentional — no backend storage, full privacy.

5. **Anthropic API model names**: Use exact strings:
   claude-sonnet-4-5, claude-haiku-4-5-20251001, claude-opus-4-5

6. **Temperature**: Always use temperature=0.1 for OpenAI/Mistral/Google calls.
   This minimizes hallucination variance. Anthropic does not expose temperature
   in the same way — use default.

7. **No st.form**: Do not wrap sidebar inputs in st.form. Use individual widgets
   with session state management.
```
