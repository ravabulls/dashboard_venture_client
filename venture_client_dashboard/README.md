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
