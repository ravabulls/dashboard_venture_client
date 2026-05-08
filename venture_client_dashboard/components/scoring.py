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
        fit_note = "Early revenue — solution exists but may need customization for Nexvia"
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
