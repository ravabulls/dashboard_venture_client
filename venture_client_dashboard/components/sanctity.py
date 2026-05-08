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
                           "Per Nexvia's Venture Client criteria, minimum runway for "
                           "pilot engagement is 9 months. Consider declining or "
                           "verifying financial data."
            })
        elif runway < 9:
            issues.append({
                "level": "warning",
                "check": "Runway Risk",
                "message": f"Runway is {runway:.1f} months. Nexvia's pilot duration is "
                           "4-6 months, leaving limited buffer for adoption phase. "
                           "Discuss bridge funding status with startup."
            })

    # CHECK 5: no-go criteria check (heuristic)
    no_go_flags = []
    if not inputs.get("reference_clients"):
        no_go_flags.append("no reference clients")
    if stage in ["Pre-Seed"] and not inputs.get("reference_clients"):
        no_go_flags.append("pre-revenue with no reference clients")

    if no_go_flags:
        issues.append({
            "level": "warning",
            "check": "No-Go Criteria",
            "message": "Potential no-go criteria detected: " + ", ".join(no_go_flags) +
                       ". Review against Nexvia's Venture Client no-go list before proceeding."
        })

    return issues
