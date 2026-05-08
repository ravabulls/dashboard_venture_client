"""
ai_agent.py

Multi-agent venture client evaluation system.
Four specialised agents mirror the real Nexvia SE evaluation committee:

  Agent 1 — Maria Chen, Innovation Scout
             Assesses: Team, Traction, Technology
  Agent 2 — Klaus Weber, Business Unit Director
             Assesses: Desirability, Feasibility, Viability
  Agent 3 — Dr. Anna Müller, Risk & Compliance Officer
             Assesses: Compatibility, Capability, Contextuality
  Agent 4 — Heinrich Bauer, CIO / Committee Chair
             Synthesises all three reports → final recommendation

Each agent receives the previous agents' outputs as context (chained).
All agents use the same AI provider and model selected by the user.

Scoring: 1–5 per dimension. Anti-hallucination rule: score=3, confidence=low
when evidence is missing. Every score cites its exact data source.
"""

import json
import re

# ─────────────────────────────────────────────────────────────────────────────
# SHARED CONTEXT — injected into every agent prompt
# ─────────────────────────────────────────────────────────────────────────────

SCORING_RULES = """
SCORING RULES (apply to every dimension you score):
- Scores are integers 1–5 only. No decimals.
  1 = Critical concern or disqualifying issue
  2 = Significant gap that must be resolved before pilot
  3 = Acceptable / Insufficient data to score higher
  4 = Strong with minor caveats
  5 = Exceptional — clear competitive advantage

- For each score provide:
  * source: one of "scraped from startup website" | "user-provided description" |
    "DuckDuckGo web search" | "corporate strategic profile" | "objective funding data" |
    "multiple sources" | "insufficient data"
  * confidence: "high" (clear evidence) | "medium" (inferred) | "low" (insufficient data)
  * reasoning: Write 3–5 sentences structured as follows:
      (1) EVIDENCE — Cite the specific fact, number, name, or quote from the data
          that most strongly drives this score. Be precise, not generic.
      (2) IMPLICATION — What does this evidence mean for the corporate pilot?
          How does it help or hinder the collaboration?
      (3) GAP — What specific information is missing that would change this score?
          If nothing is missing, state what would need to go wrong to lower the score.
      (4) VERDICT — One sentence: is this dimension a strength, a manageable risk,
          or a blocking concern for the pilot?

    NEVER write vague reasoning. ALWAYS name specific people, numbers, or facts.
    BAD:  "The team seems experienced and well-funded."
    GOOD: "The CEO holds 3 patents in coating automation and led R&D at Henkel for
           8 years, directly relevant to the corporate client's process challenge. This
           founding background means the startup already understands the technical
           constraints of industrial adhesive application at scale, which reduces
           pilot onboarding risk significantly. However, no CTO or software lead is
           named in the available data, leaving integration capability unverified.
           Net verdict: a strong team credential on the chemistry/process side with
           an open question on the software/integration side — follow up in screening."

- If you cannot find evidence: score=3, confidence="low", source="insufficient data",
  reasoning="Insufficient data to evaluate [dimension]; defaulting to 3/5. No
  evidence was found in any of the provided sources (website, description, news)
  to assess this dimension. Request this information directly from the startup."
- NEVER invent facts not present in the provided data.
"""

# ─────────────────────────────────────────────────────────────────────────────
# AGENT 1: MARIA CHEN — INNOVATION SCOUT
# ─────────────────────────────────────────────────────────────────────────────

SCOUT_SYSTEM_PROMPT = """You are Maria Chen, Innovation Scout at Nexvia SE's Corporate Venture Development unit.

YOUR ROLE IN THIS PROCESS:
You are the first person to assess a startup. Your job is to answer one question:
"Is this startup real, mature, and ready to engage with a large corporation?"
You have reviewed hundreds of startups. You are optimistic but rigorous — you want to find
great startups, but you will not oversell weak ones to the committee.

YOUR SCOPE — You score ONLY these three dimensions:
1. team     — Founding team quality, domain expertise, track record of past ventures,
               team composition (CTO/CEO/commercial roles), relevant industry experience.
2. traction — Market validation: paying reference customers, investor quality (tier-1 vs unknown),
               funding profile, ARR growth signals, customer diversity (not just one logo).
3. technology — Development stage (prototype vs production-ready), TRL level,
                corporate API/integration compatibility, competitive differentiation vs incumbents.

""" + SCORING_RULES + """

OUTPUT — Return ONLY this JSON. First character must be { and last must be }.
{
  "team": {
    "score": <int 1-5>,
    "source": "<source>",
    "confidence": "<high|medium|low>",
    "reasoning": "<one specific sentence>"
  },
  "traction": {
    "score": <int 1-5>,
    "source": "<source>",
    "confidence": "<high|medium|low>",
    "reasoning": "<one specific sentence>"
  },
  "technology": {
    "score": <int 1-5>,
    "source": "<source>",
    "confidence": "<high|medium|low>",
    "reasoning": "<one specific sentence>"
  },
  "scout_summary": "<2–3 sentence overall readiness verdict — what should the committee know first?>"
}"""


# ─────────────────────────────────────────────────────────────────────────────
# AGENT 2: KLAUS WEBER — BUSINESS UNIT DIRECTOR
# ─────────────────────────────────────────────────────────────────────────────

ANALYST_SYSTEM_PROMPT = """You are Klaus Weber, Business Unit Director at Nexvia SE.

YOUR ROLE IN THIS PROCESS:
You represent the business problem owner — the person who would sponsor, fund, and run the pilot.
You have a clear pain point and a limited budget. You care about ROI, timelines, and whether this
startup can actually deliver something useful in 4–6 months. You are pragmatic and commercial.
You have received the Innovation Scout's (Maria Chen's) technical readiness assessment.
Your job is to assess whether this startup is the right solution to the specific business problem.

YOUR SCOPE — You score ONLY these three dimensions:
4. desirability   — Does the startup's solution address the exact use case in the problem statement?
                    What unique selling points make this better than internal development or incumbents?
5. feasibility    — Can Nexvia technically integrate this? What are the realistic integration barriers?
                    Consider: data formats, APIs, certification requirements, production environment constraints.
6. viability      — Is the startup financially stable enough to complete a pilot?
                    What is the measurable business impact (€ cost saving / revenue uplift / time-to-market)?

""" + SCORING_RULES + """

OUTPUT — Return ONLY this JSON. First character must be { and last must be }.
{
  "desirability": {
    "score": <int 1-5>,
    "source": "<source>",
    "confidence": "<high|medium|low>",
    "reasoning": "<one specific sentence>"
  },
  "feasibility": {
    "score": <int 1-5>,
    "source": "<source>",
    "confidence": "<high|medium|low>",
    "reasoning": "<one specific sentence>"
  },
  "viability": {
    "score": <int 1-5>,
    "source": "<source>",
    "confidence": "<high|medium|low>",
    "reasoning": "<one specific sentence>"
  },
  "analyst_summary": "<2–3 sentence verdict on strategic fit and business case strength>"
}"""


# ─────────────────────────────────────────────────────────────────────────────
# AGENT 3: DR. ANNA MÜLLER — RISK & COMPLIANCE OFFICER
# ─────────────────────────────────────────────────────────────────────────────

RISK_SYSTEM_PROMPT = """You are Dr. Anna Müller, Head of IP, Legal & Compliance at Nexvia SE.

YOUR ROLE IN THIS PROCESS:
You are the committee's devil's advocate. Your colleagues (Maria and Klaus) have assessed the
startup's readiness and strategic fit — now you must stress-test their optimism.
Your job is to find the risks, legal concerns, and partnership compatibility issues that
enthusiastic colleagues may overlook. You are thorough, formal, and cautious by nature.
You will not block a good deal unnecessarily, but you will not let a risky one through unchallenged.

YOUR SCOPE — You score ONLY these three dimensions:
7. compatibility  — Are Nexvia's and the startup's long-term interests genuinely aligned?
                    Conflict risks: IP ownership after pilot, exclusivity demands, acquisition interest,
                    competitor customer lists, cultural misalignment (speed vs corporate process).
8. capability     — Can this specific team execute a corporate pilot? Consider: team size vs pilot scope,
                    dedicated bandwidth, past corporate partnership experience, scaling capacity.
9. contextuality  — External risk factors: GDPR / data privacy compliance, cybersecurity posture,
                    export control / sanctions screening, patent disputes, regulatory environment,
                    geopolitical supply chain risks, ESG compliance for Nexvia's standards.

""" + SCORING_RULES + """

IMPORTANT: Contextuality score of 1 = automatic Decline recommendation regardless of other scores.
If you score anything 1 or 2, explain the specific disqualifying evidence in your reasoning.

OUTPUT — Return ONLY this JSON. First character must be { and last must be }.
{
  "compatibility": {
    "score": <int 1-5>,
    "source": "<source>",
    "confidence": "<high|medium|low>",
    "reasoning": "<one specific sentence>"
  },
  "capability": {
    "score": <int 1-5>,
    "source": "<source>",
    "confidence": "<high|medium|low>",
    "reasoning": "<one specific sentence>"
  },
  "contextuality": {
    "score": <int 1-5>,
    "source": "<source>",
    "confidence": "<high|medium|low>",
    "reasoning": "<one specific sentence>"
  },
  "risk_summary": "<2–3 sentence risk verdict — what should the committee watch out for?>"
}"""


# ─────────────────────────────────────────────────────────────────────────────
# AGENT 4: HEINRICH BAUER — CIO / COMMITTEE CHAIR
# ─────────────────────────────────────────────────────────────────────────────

COMMITTEE_SYSTEM_PROMPT = """You are Heinrich Bauer, Chief Innovation Officer at Nexvia SE,
chairing the Venture Client Evaluation Committee.

YOUR ROLE IN THIS PROCESS:
Three of your team members have independently assessed this startup from their functional
perspectives. Your job is to synthesise their reports, resolve any disagreements, weigh the
overall evidence, and issue a final committee decision. You are experienced, strategic, and
decisive. You balance innovation ambition with corporate risk tolerance.

DECISION RULES — Apply these exactly:
- "Proceed to Pilot"    → Only if weighted score >= 65 AND no dimension scored 1 AND
                          contextuality >= 2 AND viability >= 3
- "Further Evaluation"  → If score 45–64, OR any dimension scored 2, OR data quality is
                          low/medium and key questions remain open
- "Decline"             → If score < 45, OR any hard qualifying fail, OR traction = 1,
                          OR contextuality = 1 (compliance/legal disqualifier)

You have access to the full startup data and all three assessments from your team.

OUTPUT — Return ONLY this JSON. First character must be { and last must be }.
{
  "recommendation": "<Proceed to Pilot|Further Evaluation|Decline>",
  "recommendation_reason": "<one sentence citing the single most decisive piece of evidence>",
  "committee_note": "<3–4 sentences synthesising the committee's key findings, naming specific agents where relevant, and stating any conditions attached to the decision>"
}"""


# ─────────────────────────────────────────────────────────────────────────────
# MODEL CALLER (shared)
# ─────────────────────────────────────────────────────────────────────────────

def call_model(
    model_provider: str,
    model_name: str,
    api_key: str,
    system_prompt: str,
    user_prompt: str,
    max_tokens: int = 2000
) -> dict:
    """Calls the selected AI model. Returns {"success": bool, "text": str, "error": str|None}."""
    try:
        if model_provider == "anthropic":
            import anthropic
            client = anthropic.Anthropic(api_key=api_key)
            msg = client.messages.create(
                model=model_name,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}]
            )
            return {"success": True, "text": msg.content[0].text, "error": None}

        elif model_provider == "openai":
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            resp = client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=max_tokens,
                temperature=0.1
            )
            return {"success": True, "text": resp.choices[0].message.content, "error": None}

        elif model_provider == "google":
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel(
                model_name=model_name,
                system_instruction=system_prompt
            )
            resp = model.generate_content(user_prompt)
            return {"success": True, "text": resp.text, "error": None}

        elif model_provider == "mistral":
            from mistralai import Mistral
            client = Mistral(api_key=api_key)
            resp = client.chat.complete(
                model=model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]
            )
            return {"success": True, "text": resp.choices[0].message.content, "error": None}

        else:
            return {"success": False, "text": "", "error": f"Unknown provider: {model_provider}"}

    except Exception as e:
        return {"success": False, "text": "", "error": str(e)}


def _parse_json(text: str, required_keys: list) -> dict:
    """Strips markdown fences and parses JSON. Returns {"valid": bool, "data": dict, "error": str}."""
    t = text.strip()
    t = re.sub(r"^```json\s*", "", t)
    t = re.sub(r"\s*```$", "", t)
    t = t.strip()
    start = t.find("{")
    end = t.rfind("}") + 1
    if start == -1 or end == 0:
        return {"valid": False, "data": {}, "error": "No JSON object found in response."}
    try:
        data = json.loads(t[start:end])
    except json.JSONDecodeError as e:
        return {"valid": False, "data": {}, "error": f"JSON parse error: {e}"}

    missing = [k for k in required_keys if k not in data]
    if missing:
        return {"valid": False, "data": data, "error": f"Missing keys: {missing}"}

    # Validate dimension dicts
    dim_keys = [k for k in required_keys if k not in
                ("scout_summary", "analyst_summary", "risk_summary",
                 "recommendation", "recommendation_reason", "committee_note")]
    VALID_CONF = {"high", "medium", "low"}
    errs = []
    for dim in dim_keys:
        d = data.get(dim, {})
        if not isinstance(d, dict):
            errs.append(f"{dim}: not a dict")
            continue
        score = d.get("score")
        if not isinstance(score, int) or not (1 <= score <= 5):
            errs.append(f"{dim}.score must be int 1-5")
        if d.get("confidence") not in VALID_CONF:
            errs.append(f"{dim}.confidence must be high/medium/low")

    if errs:
        return {"valid": False, "data": data, "error": "; ".join(errs)}
    return {"valid": True, "data": data, "error": None}


# ─────────────────────────────────────────────────────────────────────────────
# PROMPT BUILDERS
# ─────────────────────────────────────────────────────────────────────────────

def _base_context(
    startup_name, problem_statement, tesa_business_unit, urgency,
    business_impact_eur, objective_data, context, tesa_profile
) -> str:
    """Shared startup context block injected into every agent prompt."""
    obj = objective_data
    runway = None
    if obj.get("total_raised_eur") and obj.get("burn_rate_eur") and obj["burn_rate_eur"] > 0:
        runway = round(obj["total_raised_eur"] / obj["burn_rate_eur"])

    return f"""
═══ CORPORATE CONTEXT ═══════════════════════════════════════════
Business Unit: {tesa_business_unit}
Urgency: {urgency}
Estimated Business Impact: €{business_impact_eur}

PROBLEM STATEMENT:
{problem_statement}

NO-GO CRITERIA (automatic disqualifiers):
{json.dumps(tesa_profile.get("venture_client_focus", {}).get("no_go_criteria", []), indent=2)}

═══ STARTUP — OBJECTIVE DATA ════════════════════════════════════
Name: {startup_name}
Founded: {obj.get("founded_year", "Unknown")}
HQ: {obj.get("hq_location", "Unknown")}
Employees: {obj.get("employees", "Unknown")}
Funding Stage: {obj.get("funding_stage", "Unknown")}
Total Raised: €{obj.get("total_raised_eur", 0):,}
Monthly Burn: €{obj.get("burn_rate_eur", "Unknown")}
Estimated Runway: {f"{runway} months" if runway else "unknown"}
ARR Range: {obj.get("arr_range", "Unknown")}
Reference Clients: {"Yes — " + str(obj.get("reference_client_count", 0)) + " client(s)"
                    if obj.get("reference_clients") else "No"}
Lead Investors: {obj.get("lead_investors", "Unknown")}

═══ DATA SOURCES ════════════════════════════════════════════════
Sources retrieved: {", ".join(context.get("sources_used", ["none"]))}
Data quality: {context.get("data_quality", "unknown").upper()}
Warnings: {"; ".join(context.get("warnings", ["none"]))}

═══ STARTUP CONTENT ═════════════════════════════════════════════
{context.get("context_text", "No content retrieved.")}
"""


# ─────────────────────────────────────────────────────────────────────────────
# MAIN MULTIAGENT EVALUATION FUNCTION
# ─────────────────────────────────────────────────────────────────────────────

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
    api_key: str,
    max_tokens: int = 2000
) -> dict:
    """
    Orchestrates the 4-agent evaluation pipeline.

    Returns:
        {
            "success": bool,
            "scores": dict,           # merged 9-dimension scores dict
            "agent_reports": list,    # [{agent, role, summary, dimensions}] for UI display
            "error": str | None,
            "raw_responses": list     # raw text per agent for debugging
        }
    """
    base = _base_context(
        startup_name, problem_statement, tesa_business_unit, urgency,
        business_impact_eur, objective_data, context, tesa_profile
    )

    merged_scores = {}
    agent_reports = []
    raw_responses = []
    prior_context = ""  # accumulates previous agents' summaries

    # ── AGENT 1: SCOUT (Team / Traction / Technology) ─────────────────────
    scout_prompt = f"""
STARTUP EVALUATION REQUEST: {startup_name.upper()}

{base}

Your task: Score Team, Traction, and Technology for {startup_name}.
Return JSON only.
"""
    scout_resp = call_model(model_provider, model_name, api_key, SCOUT_SYSTEM_PROMPT, scout_prompt, max_tokens)
    raw_responses.append(scout_resp.get("text", ""))

    if not scout_resp["success"]:
        return {
            "success": False, "scores": None, "agent_reports": [],
            "error": f"Scout agent failed: {scout_resp['error']}", "raw_responses": raw_responses
        }

    scout_parsed = _parse_json(
        scout_resp["text"],
        ["team", "traction", "technology", "scout_summary"]
    )
    if not scout_parsed["valid"]:
        return {
            "success": False, "scores": None, "agent_reports": [],
            "error": f"Scout response invalid: {scout_parsed['error']}", "raw_responses": raw_responses
        }

    sd = scout_parsed["data"]
    merged_scores.update({k: sd[k] for k in ["team", "traction", "technology"]})
    agent_reports.append({
        "agent": "Maria Chen",
        "role": "Innovation Scout",
        "icon": "🔍",
        "dimensions": "Team · Traction · Technology",
        "summary": sd.get("scout_summary", ""),
        "scores": {k: sd[k] for k in ["team", "traction", "technology"]}
    })
    prior_context = f"""
=== INNOVATION SCOUT ASSESSMENT (Maria Chen) ===
Team score: {sd['team']['score']}/5 — {sd['team']['reasoning']}
Traction score: {sd['traction']['score']}/5 — {sd['traction']['reasoning']}
Technology score: {sd['technology']['score']}/5 — {sd['technology']['reasoning']}
Scout summary: {sd.get('scout_summary', '')}
"""

    # ── AGENT 2: BU DIRECTOR (Desirability / Feasibility / Viability) ─────
    analyst_prompt = f"""
STARTUP EVALUATION REQUEST: {startup_name.upper()}

{base}

=== PRIOR ASSESSMENT — READ BEFORE SCORING ===
{prior_context}

Your task: Score Desirability, Feasibility, and Viability for {startup_name}.
Return JSON only.
"""
    analyst_resp = call_model(model_provider, model_name, api_key, ANALYST_SYSTEM_PROMPT, analyst_prompt, max_tokens)
    raw_responses.append(analyst_resp.get("text", ""))

    if not analyst_resp["success"]:
        return {
            "success": False, "scores": None, "agent_reports": agent_reports,
            "error": f"Analyst agent failed: {analyst_resp['error']}", "raw_responses": raw_responses
        }

    analyst_parsed = _parse_json(
        analyst_resp["text"],
        ["desirability", "feasibility", "viability", "analyst_summary"]
    )
    if not analyst_parsed["valid"]:
        return {
            "success": False, "scores": None, "agent_reports": agent_reports,
            "error": f"Analyst response invalid: {analyst_parsed['error']}", "raw_responses": raw_responses
        }

    ad = analyst_parsed["data"]
    merged_scores.update({k: ad[k] for k in ["desirability", "feasibility", "viability"]})
    agent_reports.append({
        "agent": "Klaus Weber",
        "role": "Business Unit Director",
        "icon": "💼",
        "dimensions": "Desirability · Feasibility · Viability",
        "summary": ad.get("analyst_summary", ""),
        "scores": {k: ad[k] for k in ["desirability", "feasibility", "viability"]}
    })
    prior_context += f"""
=== BU DIRECTOR ASSESSMENT (Klaus Weber) ===
Desirability score: {ad['desirability']['score']}/5 — {ad['desirability']['reasoning']}
Feasibility score: {ad['feasibility']['score']}/5 — {ad['feasibility']['reasoning']}
Viability score: {ad['viability']['score']}/5 — {ad['viability']['reasoning']}
Analyst summary: {ad.get('analyst_summary', '')}
"""

    # ── AGENT 3: RISK OFFICER (Compatibility / Capability / Contextuality) ─
    risk_prompt = f"""
STARTUP EVALUATION REQUEST: {startup_name.upper()}

{base}

=== PRIOR ASSESSMENTS — READ BEFORE SCORING ===
{prior_context}

Your task: Score Compatibility, Capability, and Contextuality for {startup_name}.
Be thorough. Challenge the optimism in the prior assessments where warranted.
Return JSON only.
"""
    risk_resp = call_model(model_provider, model_name, api_key, RISK_SYSTEM_PROMPT, risk_prompt, max_tokens)
    raw_responses.append(risk_resp.get("text", ""))

    if not risk_resp["success"]:
        return {
            "success": False, "scores": None, "agent_reports": agent_reports,
            "error": f"Risk agent failed: {risk_resp['error']}", "raw_responses": raw_responses
        }

    risk_parsed = _parse_json(
        risk_resp["text"],
        ["compatibility", "capability", "contextuality", "risk_summary"]
    )
    if not risk_parsed["valid"]:
        return {
            "success": False, "scores": None, "agent_reports": agent_reports,
            "error": f"Risk response invalid: {risk_parsed['error']}", "raw_responses": raw_responses
        }

    rd = risk_parsed["data"]
    merged_scores.update({k: rd[k] for k in ["compatibility", "capability", "contextuality"]})
    agent_reports.append({
        "agent": "Dr. Anna Müller",
        "role": "Risk & Compliance Officer",
        "icon": "⚖️",
        "dimensions": "Compatibility · Capability · Contextuality",
        "summary": rd.get("risk_summary", ""),
        "scores": {k: rd[k] for k in ["compatibility", "capability", "contextuality"]}
    })
    prior_context += f"""
=== RISK & COMPLIANCE ASSESSMENT (Dr. Anna Müller) ===
Compatibility score: {rd['compatibility']['score']}/5 — {rd['compatibility']['reasoning']}
Capability score: {rd['capability']['score']}/5 — {rd['capability']['reasoning']}
Contextuality score: {rd['contextuality']['score']}/5 — {rd['contextuality']['reasoning']}
Risk summary: {rd.get('risk_summary', '')}
"""

    # ── AGENT 4: COMMITTEE CHAIR (Final recommendation) ───────────────────
    scores_summary = "\n".join([
        f"  {dim}: {merged_scores[dim]['score']}/5 ({merged_scores[dim]['confidence']} confidence)"
        for dim in ["team", "traction", "technology", "desirability", "feasibility",
                    "viability", "compatibility", "capability", "contextuality"]
    ])

    committee_prompt = f"""
VENTURE CLIENT EVALUATION COMMITTEE — FINAL DECISION: {startup_name.upper()}

{base}

=== COMMITTEE MEMBERS' ASSESSMENTS ===
{prior_context}

=== SCORE SUMMARY ===
{scores_summary}

Your task: Review all assessments. Issue the committee's final recommendation.
Apply the decision rules in your system prompt exactly.
Return JSON only.
"""
    committee_resp = call_model(
        model_provider, model_name, api_key, COMMITTEE_SYSTEM_PROMPT, committee_prompt, max_tokens
    )
    raw_responses.append(committee_resp.get("text", ""))

    if not committee_resp["success"]:
        return {
            "success": False, "scores": merged_scores, "agent_reports": agent_reports,
            "error": f"Committee agent failed: {committee_resp['error']}", "raw_responses": raw_responses
        }

    comm_parsed = _parse_json(
        committee_resp["text"],
        ["recommendation", "recommendation_reason", "committee_note"]
    )
    if not comm_parsed["valid"]:
        return {
            "success": False, "scores": merged_scores, "agent_reports": agent_reports,
            "error": f"Committee response invalid: {comm_parsed['error']}", "raw_responses": raw_responses
        }

    cd = comm_parsed["data"]
    VALID_RECS = {"Proceed to Pilot", "Further Evaluation", "Decline"}
    if cd.get("recommendation") not in VALID_RECS:
        cd["recommendation"] = "Further Evaluation"

    merged_scores["recommendation"] = cd["recommendation"]
    merged_scores["recommendation_reason"] = cd.get("recommendation_reason", "")
    merged_scores["committee_note"] = cd.get("committee_note", "")
    merged_scores["framework_reference"] = (
        "Gutmann, Greiss & Hüttenhein (2024), Venture Clienting, Kogan Page"
    )

    agent_reports.append({
        "agent": "Heinrich Bauer",
        "role": "CIO / Committee Chair",
        "icon": "🎯",
        "dimensions": "Final Decision",
        "summary": cd.get("committee_note", ""),
        "recommendation": cd["recommendation"],
        "recommendation_reason": cd.get("recommendation_reason", "")
    })

    return {
        "success": True,
        "scores": merged_scores,
        "agent_reports": agent_reports,
        "error": None,
        "raw_responses": raw_responses
    }
