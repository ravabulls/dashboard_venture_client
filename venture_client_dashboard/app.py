"""
app.py — Main Streamlit Application
"""

import streamlit as st
import json
import os
import pandas as pd

st.set_page_config(
    page_title="Venture Client Dashboard | Nexvia SE",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

from components.session import init_session, load_demo_data, add_to_pipeline, \
    remove_from_pipeline, clear_pipeline
from components.sanctity import run_sanctity_checks
from components.web_scraper import scrape_website, search_news, build_context
from components.ai_agent import evaluate_startup
from components.scoring import calculate_qualifying, calculate_overall_score
from components import charts, pdf_export

@st.cache_data
def load_tesa_profile():
    path = os.path.join(os.path.dirname(__file__), "data", "tesa_profile.json")
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)

tesa_profile = load_tesa_profile()
init_session()

if not st.session_state.pipeline:
    load_demo_data()

REC_ICONS = {"Proceed to Pilot": "🟢", "Further Evaluation": "🟡", "Decline": "🔴"}
REC_COLORS = {"Proceed to Pilot": "#2ECC71", "Further Evaluation": "#F39C12", "Decline": "#E74C3C"}


def get_startup_scores(startup: dict):
    """Returns (ai_scores, qualifying, overall) — computing qualifying on-the-fly if missing."""
    ai_scores = startup.get("ai_scores", {})
    qualifying = startup.get("qualifying_result") or {}
    if not qualifying.get("criteria"):
        obj = {
            "funding_stage": startup.get("funding_stage", ""),
            "total_raised_eur": startup.get("total_raised_eur", 0),
            "burn_rate_eur": startup.get("burn_rate_eur", 0),
            "hq_location": startup.get("hq_location", ""),
            "reference_clients": startup.get("reference_clients", False),
            "reference_client_count": startup.get("reference_client_count", 0),
            "arr_range": startup.get("arr_range", ""),
            "problem_statement": startup.get("problem_statement", ""),
        }
        qualifying = calculate_qualifying(obj)
    overall = calculate_overall_score(qualifying["qualifying_score"], ai_scores)
    if startup.get("is_demo"):
        stored_score = startup.get("overall_score")
        stored_rec = startup.get("recommendation")
        if stored_score is not None:
            overall["overall"] = float(stored_score)
        if stored_rec:
            overall["recommendation"] = stored_rec
            overall["recommendation_color"] = REC_COLORS.get(stored_rec, "#F39C12")
    return ai_scores, qualifying, overall


# ── CUSTOM CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Hide Streamlit deploy/toolbar bar so it does not overlap the app header */
    [data-testid="stToolbar"]   { display: none !important; }
    [data-testid="stDecoration"]{ display: none !important; }
    [data-testid="stHeader"]    { background-color: transparent !important; height: 0 !important; }

    .stApp { background-color: #0F1117; }
    .block-container { padding-top: 0.5rem; padding-bottom: 1rem; }
    [data-testid="stSidebar"] { background-color: #1C2333; }

    /* ── TAB BUTTONS — clearly visible ── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background-color: #1C2333;
        border-radius: 10px;
        padding: 6px 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #2C3E50;
        border-radius: 8px;
        padding: 10px 22px;
        color: #FAFAFA !important;
        font-weight: 600;
        font-size: 14px;
        min-width: 180px;
        text-align: center;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background-color: #3D5166;
        color: #FAFAFA !important;
    }
    .stTabs [aria-selected="true"] {
        background-color: #2ECC71 !important;
        color: #0F1117 !important;
    }
    .stTabs [data-baseweb="tab-highlight"] { display: none; }
    .stTabs [data-baseweb="tab-border"]    { display: none; }

    /* ── Help popover button — styled to match Streamlit's native ? icon ── */
    button[data-testid="stPopoverButton"] {
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        box-sizing: border-box !important;
        width: 20px !important;
        height: 20px !important;
        min-width: 20px !important;
        min-height: 20px !important;
        max-width: 20px !important;
        max-height: 20px !important;
        padding: 0 !important;
        margin: 4px 2px !important;
        border-radius: 50% !important;
        border: 1.5px solid #7F8C8D !important;
        background-color: transparent !important;
        color: #7F8C8D !important;
        font-size: 12px !important;
        font-style: normal !important;
        font-weight: 600 !important;
        font-family: sans-serif !important;
        line-height: 1 !important;
        cursor: help !important;
        overflow: hidden !important;
        flex-shrink: 0 !important;
        gap: 0 !important;
    }
    button[data-testid="stPopoverButton"] svg {
        display: none !important;
    }
    button[data-testid="stPopoverButton"]:hover {
        border-color: #4A90D9 !important;
        color: #4A90D9 !important;
        background-color: rgba(74, 144, 217, 0.1) !important;
    }

    .section-header {
        color: #2ECC71; font-size: 13px; font-weight: 700;
        text-transform: uppercase; letter-spacing: 1px;
        margin: 16px 0 8px 0; padding-bottom: 4px;
        border-bottom: 1px solid #2C3E50;
    }
    .score-card {
        background: #1C2333; border-radius: 8px;
        padding: 12px; margin: 6px 0; border-left: 4px solid;
    }
    .score-card-green  { border-color: #2ECC71; }
    .score-card-amber  { border-color: #F39C12; }
    .score-card-red    { border-color: #E74C3C; }
    .score-card-blue   { border-color: #3498DB; }
    .rec-badge {
        display: inline-block; padding: 6px 16px;
        border-radius: 20px; font-weight: 700; font-size: 15px;
    }
    .source-tag {
        background: #2C3E50; color: #95A5A6;
        padding: 2px 8px; border-radius: 4px;
        font-size: 11px; font-family: monospace;
    }
    .sanctity-error {
        background: rgba(231,76,60,0.15); border: 1px solid #E74C3C;
        border-radius: 6px; padding: 10px 14px; margin: 6px 0; color: #FAFAFA;
    }
    .sanctity-warning {
        background: rgba(243,156,18,0.15); border: 1px solid #F39C12;
        border-radius: 6px; padding: 10px 14px; margin: 6px 0; color: #FAFAFA;
    }
    .conf-high   { color: #2ECC71; }
    .conf-medium { color: #F39C12; }
    .conf-low    { color: #E74C3C; }
    .framework-cite { font-size: 11px; color: #7F8C8D; font-style: italic; margin-top: 8px; }
    .stButton > button { border-radius: 6px; font-weight: 600; }
    .agent-card {
        background: #1C2333; border-radius: 10px;
        padding: 14px 16px; margin: 8px 0;
        border-left: 4px solid #3498DB;
    }
    .qual-card {
        border-radius: 8px; padding: 12px 8px; text-align: center; margin: 2px;
    }
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## ⚡ Venture Client Dashboard")
    st.markdown("<p style='color:#7F8C8D;font-size:12px;'>Nexvia SE · Powered by AI</p>",
                unsafe_allow_html=True)
    st.divider()

    st.markdown('<div class="section-header">🤖 AI Configuration</div>', unsafe_allow_html=True)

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
        type="password", value=st.session_state.api_key,
        help="Stored only in this browser session. Never saved to disk."
    )
    st.session_state.api_key = api_key_input

    if api_key_input:
        st.success("✓ API key set", icon="🔐")
    else:
        st.info("Enter API key to enable AI evaluation. Demo data is always visible.", icon="ℹ️")
    st.markdown('<p class="framework-cite">🔒 Session-only. Never stored.</p>',
                unsafe_allow_html=True)

    max_tokens = st.slider(
        "Max Tokens per Agent",
        min_value=500, max_value=4000, value=st.session_state.get("max_tokens", 2000), step=100,
        help="Controls how much text each AI agent can write. More tokens = longer, more detailed reasoning — but also higher API cost."
    )
    st.session_state.max_tokens = max_tokens
    if max_tokens > 2500:
        st.warning(f"⚠ {max_tokens} tokens × 4 agents = up to {max_tokens * 4:,} tokens per evaluation. This will increase your API charge significantly.", icon="💸")
    elif max_tokens > 1500:
        st.caption(f"Balanced: {max_tokens} tokens gives thorough reasoning at moderate cost.")
    else:
        st.caption(f"Compact: {max_tokens} tokens gives concise reasoning at lower cost.")

    with st.expander("🔒 Data & Privacy (GDPR)"):
        st.markdown("""
**What is sent to the AI provider when you evaluate a startup:**
- Startup name, website URL, founding year, HQ location, funding data
- The description and financial information you entered
- Your problem statement and business unit context
- A summary of the corporate strategic profile
- Scraped website text and news headlines (publicly available data)

**What is NOT sent:**
- Your API key (used only for authentication — not logged or stored)
- Any data after this browser session ends — no server-side storage

**Provider API policies — data is not used for AI training:**
[Anthropic](https://www.anthropic.com/privacy) · [OpenAI](https://openai.com/policies/api-data-usage-policies) · [Google](https://ai.google.dev/gemini-api/terms) · [Mistral](https://mistral.ai/terms/)

**Best practice:** Do not enter employee names, personal contact details, or classified internal data beyond what is necessary for evaluating the startup.
        """)

    st.divider()

    st.markdown('<div class="section-header">📋 Problem Context</div>', unsafe_allow_html=True)

    problem_statement = st.text_area(
        "Problem Statement *", height=100,
        placeholder="Describe the business challenge Nexvia needs to solve. "
                    "Include: current workaround, pain, measurable impact. Minimum 50 characters.",
        help="A precise problem statement helps the AI assess whether the startup's solution "
             "genuinely addresses Nexvia's challenge."
    )
    innovation_type = st.radio(
        "Innovation Type Sought",
        ["Process Innovation", "Product Innovation", "Business Model Innovation"],
        help="Process = improve how Nexvia operates. Product = improve Nexvia's products. "
             "Business Model = new ways of creating/capturing value."
    )
    tesa_business_unit = st.selectbox(
        "Business Unit",
        ["Automotive", "Electronics", "Consumer/Home", "Medical", "Industrial",
         "Sustainability", "Digitalization", "General"],
        help="The business unit that owns this problem. Aligns AI scoring with Nexvia's specific priorities."
    )
    urgency = st.selectbox(
        "Urgency",
        ["Exploratory", "Medium — within 12 months",
         "High — within 6 months", "Critical — within 3 months"]
    )
    business_impact = st.text_input(
        "Estimated Business Impact (€)", placeholder="e.g. 500000",
        help="Annual cost saving or revenue potential if the problem is solved."
    )
    st.divider()

    st.markdown('<div class="section-header">🚀 Evaluate a Startup</div>', unsafe_allow_html=True)
    st.markdown("""
<div style="background:#1a2744;border-radius:8px;padding:10px 12px;margin-bottom:10px;
            border-left:3px solid #3498DB;font-size:12px;color:#BDC3C7;">
<b style="color:#3498DB;">How to evaluate multiple startups:</b><br>
<b>1.</b> Fill in startup data below &amp; click <b>Evaluate</b><br>
<b>2.</b> Result appears in the <i>Evaluate Startup</i> tab<br>
<b>3.</b> Click <b>Start Next Startup</b> and repeat<br>
<b>4.</b> Compare all startups in the <i>Pipeline</i> tab
</div>
""", unsafe_allow_html=True)

    startup_name = st.text_input("Startup Name *", placeholder="e.g. BondAI")
    startup_url = st.text_input("Website URL", placeholder="https://startup.com",
                                help="AI will attempt to scrape this URL for additional context.")

    col1, col2 = st.columns(2)
    with col1:
        founded_year = st.number_input("Founded Year", min_value=2000, max_value=2025,
                                       value=2021, step=1)
    with col2:
        hq_location = st.selectbox("HQ Location",
            ["Germany", "Austria", "Switzerland", "Netherlands", "France",
             "Sweden", "Finland", "UK", "USA", "India", "Other EU", "Other"])

    col3, col4 = st.columns(2)
    with col3:
        funding_stage = st.selectbox("Funding Stage",
            ["Pre-Seed", "Seed", "Series A", "Series B", "Series C",
             "Growth", "Bootstrapped", "Unknown"])
    with col4:
        total_raised = st.number_input("Total Raised (€)", min_value=0,
                                       max_value=100000000, value=0, step=100000)

    col5, col6 = st.columns(2)
    with col5:
        burn_rate = st.number_input("Monthly Burn (€)", min_value=0,
                                    max_value=5000000, value=0, step=10000)
    with col6:
        employees = st.number_input("Employees", min_value=1, max_value=10000,
                                    value=10, step=1)

    arr_range = st.selectbox("Annual Recurring Revenue (ARR)",
        ["Pre-revenue", "<€100K", "€100K–1M", "€1M–10M", ">€10M"])

    col7, col8 = st.columns(2)
    with col7:
        has_refs = st.checkbox("Has reference clients?", value=False)
    with col8:
        ref_count = st.number_input("# of ref. clients", min_value=0, max_value=100,
                                    value=0, step=1, disabled=not has_refs)

    lead_investors = st.text_input("Lead Investors", placeholder="e.g. Sequoia, Munich Angels")
    description = st.text_area(
        "Startup Description *", height=140,
        placeholder="Paste the startup's pitch or website summary. "
                    "Include: what they do, team background, technology, customers, achievements. "
                    "Minimum 80 words for reliable AI scoring.",
        help="Primary input for AI scoring. More detail = higher confidence."
    )
    st.divider()

    st.markdown('<div class="section-header">⚡ Actions</div>', unsafe_allow_html=True)
    privacy_confirmed = st.checkbox(
        "I confirm no personal data is included",
        value=st.session_state.get("privacy_confirmed", False),
        help=(
            "Confirm that the description and problem statement do not contain personal data "
            "(employee names, personal contacts, internal project codes) beyond what is needed "
            "for startup evaluation. Required before AI evaluation runs."
        )
    )
    st.session_state.privacy_confirmed = privacy_confirmed
    evaluate_btn = st.button("🤖 Evaluate with AI", type="primary",
                             use_container_width=True,
                             disabled=not st.session_state.api_key)
    if not st.session_state.api_key:
        st.caption("⚠ Add API key above to enable AI evaluation")

    col_a, col_b = st.columns(2)
    with col_a:
        next_btn = st.button("✚ Start Next Startup", use_container_width=True,
                             help="Keeps your pipeline. Clears the form so you can enter a new startup.")
    with col_b:
        clear_btn = st.button("🗑 Clear Pipeline", type="secondary",
                              use_container_width=True,
                              help="Removes all startups from the pipeline (including demos).")
    st.session_state.show_raw_response = st.checkbox("Show raw AI response (debug)", value=False)

    # ─── EVALUATION TRIGGER ───────────────────────────────────────────────
    if evaluate_btn:
        if not startup_name:
            st.error("Please enter a startup name.")
        elif not problem_statement or len(problem_statement) < 50:
            st.error("Problem statement too short (minimum 50 characters).")
        elif not description or len(description.split()) < 30:
            st.error("Description too short (minimum 30 words).")
        elif not st.session_state.get("privacy_confirmed", False):
            st.error("Please tick the data privacy confirmation above the Evaluate button before running AI evaluation.")
        else:
            with st.spinner("Running sanity checks..."):
                objective_data = {
                    "founded_year": founded_year, "hq_location": hq_location,
                    "funding_stage": funding_stage, "total_raised_eur": total_raised,
                    "burn_rate_eur": burn_rate, "arr_range": arr_range,
                    "employees": employees, "reference_clients": has_refs,
                    "reference_client_count": ref_count if has_refs else 0,
                    "lead_investors": lead_investors, "problem_statement": problem_statement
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

            # ── 4-AGENT EVALUATION ────────────────────────────────────────
            provider_label = MODEL_OPTIONS[selected_provider]['label']
            agent_steps = [
                ("🔍 Maria Chen (Innovation Scout) — assessing Team, Traction, Technology...", 1),
                ("💼 Klaus Weber (BU Director) — assessing Desirability, Feasibility, Viability...", 2),
                ("⚖️ Dr. Anna Müller (Risk Officer) — stress-testing assumptions...", 3),
                ("🎯 Heinrich Bauer (Committee Chair) — issuing final decision...", 4),
            ]
            progress_ph = st.empty()
            ai_result = None
            for step_label, _ in agent_steps:
                progress_ph.info(f"{step_label} *(via {provider_label})*")

            with st.spinner("Running evaluation committee (4 agents)..."):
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
                    api_key=st.session_state.api_key,
                    max_tokens=st.session_state.get("max_tokens", 2000)
                )
            progress_ph.empty()

            if not ai_result["success"]:
                st.error(f"AI evaluation failed: {ai_result['error']}")
                if st.session_state.show_raw_response and ai_result.get("raw_responses"):
                    for i, raw in enumerate(ai_result["raw_responses"], 1):
                        st.code(raw, language="json")
            else:
                qualifying_result = calculate_qualifying(objective_data)
                overall_result = calculate_overall_score(
                    qualifying_result["qualifying_score"], ai_result["scores"]
                )
                # Committee recommendation overrides calculated one when available
                if ai_result["scores"].get("recommendation"):
                    overall_result["recommendation"] = ai_result["scores"]["recommendation"]
                    overall_result["recommendation_color"] = REC_COLORS.get(
                        ai_result["scores"]["recommendation"], "#F39C12"
                    )
                st.session_state.evaluation_result = ai_result["scores"]
                st.session_state.qualifying_result = qualifying_result
                st.session_state.overall_result = overall_result
                st.session_state.agent_reports = ai_result.get("agent_reports", [])
                st.session_state.last_evaluated_name = startup_name

                pipeline_entry = {
                    "name": startup_name, "website": startup_url,
                    "hq_location": hq_location, "funding_stage": funding_stage,
                    "total_raised_eur": total_raised, "burn_rate_eur": burn_rate,
                    "arr_range": arr_range, "employees": employees,
                    "reference_clients": has_refs,
                    "reference_client_count": ref_count if has_refs else 0,
                    "lead_investors": lead_investors,
                    "tesa_business_unit": tesa_business_unit,
                    "innovation_type": innovation_type, "urgency": urgency,
                    "problem_statement": problem_statement, "description": description,
                    "ai_scores": ai_result["scores"],
                    "agent_reports": ai_result.get("agent_reports", []),
                    "qualifying_result": qualifying_result,
                    "overall_score": overall_result["overall"],
                    "recommendation": overall_result["recommendation"],
                    "data_sources": context.get("sources_used", []),
                    "vc_stage": "Assessment",
                    "is_demo": False
                }
                # Auto-remove demo startups the first time a real startup is evaluated
                has_real = any(not s.get("is_demo") for s in st.session_state.pipeline)
                if not has_real:
                    st.session_state.pipeline = [
                        s for s in st.session_state.pipeline if not s.get("is_demo")
                    ]

                add_to_pipeline(pipeline_entry)
                st.rerun()

    if next_btn:
        # Keep pipeline intact — just signal the app to show an empty form
        st.session_state.pop("last_evaluated_name", None)
        st.rerun()

    if clear_btn:
        clear_pipeline()
        st.session_state.evaluation_result = {}
        st.session_state.qualifying_result = {}
        st.session_state.overall_result = {}
        st.session_state.pop("last_evaluated_name", None)
        st.rerun()


# ═══════════════════════════════════════════════════════════════════════════
# MAIN PANEL — 4 TABS
# ═══════════════════════════════════════════════════════════════════════════
pipeline = st.session_state.pipeline
VC_STAGES = ["Discovery", "Assessment", "Buy", "Pilot", "Adoption"]
VC_STAGE_DESC = {
    "Discovery":  "Identifying and sourcing relevant startups for this problem",
    "Assessment": "Evaluating startup fit — qualifying check, AI scoring, recommendation",
    "Buy":        "Formal procurement, legal review, and pilot contract sign-off",
    "Pilot":      "Running the time-boxed proof-of-concept (typically 4–6 months)",
    "Adoption":   "Scaling the validated solution to full production deployment",
}

tab1, tab2, tab3, tab4 = st.tabs([
    "📊  Evaluate Startup",
    "🗂  Evaluation Pipeline",
    "📈  Unit KPIs",
    "📖  VC Process",
])


# ─────────────────────────────────────────────────────────────────────────────
# TAB 1: EVALUATE
# ─────────────────────────────────────────────────────────────────────────────
with tab1:
    if not pipeline:
        st.info("No startups loaded. Add one using the sidebar.")
    else:
        # ── STARTUP SELECTOR ─────────────────────────────────────────────
        def fmt_option(name):
            s = next((x for x in pipeline if x["name"] == name), {})
            prefix = "⭐" if s.get("is_demo") else "✓"
            icon = REC_ICONS.get(s.get("recommendation", ""), "⚪")
            return f"{prefix} {name}   {icon} {s.get('recommendation', '')}"

        default_name = st.session_state.get("last_evaluated_name", pipeline[0]["name"])
        if not any(s["name"] == default_name for s in pipeline):
            default_name = pipeline[0]["name"]
        default_idx = [s["name"] for s in pipeline].index(default_name)

        col_sel, col_sel_help = st.columns([6, 1])
        with col_sel:
            st.markdown("#### Select a startup to view its full evaluation")
            selected_name = st.selectbox(
                "startup_selector", label_visibility="collapsed",
                options=[s["name"] for s in pipeline],
                format_func=fmt_option,
                index=default_idx
            )
        with col_sel_help:
            st.markdown("<br>", unsafe_allow_html=True)
            with st.popover("?"):
                st.markdown(
                    "<b>How does this dropdown work?</b><br><br>"
                    "Three demo startups are pre-loaded (marked ⭐) to show how the tool works:<br><br>"
                    "<table style='width:100%;border-collapse:collapse;font-size:12px;'>"
                    "<tr style='border-bottom:1px solid #3C4A5C;'>"
                    "<td style='padding:4px 6px;color:#7EB8F7;font-weight:700;'>Startup</td>"
                    "<td style='padding:4px 6px;color:#7EB8F7;font-weight:700;'>What they do</td>"
                    "<td style='padding:4px 6px;color:#7EB8F7;font-weight:700;'>Outcome</td></tr>"
                    "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'>⭐ <b>BondAI</b></td>"
                    "<td style='padding:4px 6px;'>AI optimises adhesive application in real-time</td>"
                    "<td style='padding:4px 6px;color:#2ECC71;'>🟢 Pilot</td></tr>"
                    "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'>⭐ <b>SealSense</b></td>"
                    "<td style='padding:4px 6px;'>IoT sensors monitoring bond quality as tape is applied</td>"
                    "<td style='padding:4px 6px;color:#F39C12;'>🟡 Evaluate</td></tr>"
                    "<tr><td style='padding:4px 6px;'>⭐ <b>CircuLink</b></td>"
                    "<td style='padding:4px 6px;'>B2B marketplace for sustainable bio-material suppliers</td>"
                    "<td style='padding:4px 6px;color:#E74C3C;'>🔴 Decline</td></tr>"
                    "</table><br>"
                    "Select any startup from the dropdown to view its full evaluation.<br><br>"
                    "To <b>evaluate a new startup</b>, fill in the sidebar and click <b>🤖 Evaluate with AI</b>.<br><br>"
                    "To <b>compare side by side</b>, go to the <b>🗂 Evaluation Pipeline</b> tab.",
                    unsafe_allow_html=True
                )

        st.divider()

        # Load selected startup
        sel = next(s for s in pipeline if s["name"] == selected_name)
        eval_scores, qualifying, overall = get_startup_scores(sel)

        # Sanctity warnings (for newly evaluated startups only)
        if not sel.get("is_demo") and st.session_state.get("sanctity_issues"):
            warn_list = [i for i in st.session_state.sanctity_issues if i["level"] == "warning"]
            if warn_list:
                with st.expander(f"⚠ {len(warn_list)} sanity check warning(s)", expanded=False):
                    for w in warn_list:
                        st.markdown(
                            f'<div class="sanctity-warning"><b>{w["check"]}:</b> {w["message"]}</div>',
                            unsafe_allow_html=True
                        )

        # ── HEADER ───────────────────────────────────────────────────────
        col_title, col_rec = st.columns([3, 1])
        with col_title:
            st.markdown(f"## {selected_name}")
            desc_text = sel.get("description", "")
            bu = sel.get("tesa_business_unit", "")
            if desc_text:
                with st.popover("?"):
                    st.markdown(f"**What does {selected_name} do?**")
                    if bu:
                        st.markdown(f"**Relevant business area:** {bu}")
                    st.markdown(desc_text)
                    if sel.get("is_demo"):
                        st.caption("Pre-loaded demo — illustrative example only.")
            src = sel.get("data_sources", [])
            if src:
                st.markdown(
                    f'<span class="source-tag">Data sources: {" · ".join(src)}</span>',
                    unsafe_allow_html=True
                )
        with col_rec:
            rec = overall.get("recommendation", "Further Evaluation")
            rec_color = overall.get("recommendation_color", "#F39C12")
            st.markdown(
                f'<div style="text-align:right;margin-top:20px;">'
                f'<span class="rec-badge" style="background:{rec_color};color:white;">'
                f'{rec}</span></div>',
                unsafe_allow_html=True
            )

        st.divider()

        # ── VC STAGE TRACKER ─────────────────────────────────────────────
        cur_stage = sel.get("vc_stage", "Assessment")
        stage_idx_cur = VC_STAGES.index(cur_stage) if cur_stage in VC_STAGES else 1
        stcol_bar, stcol_sel = st.columns([3, 1])
        with stcol_bar:
            cells = ""
            for i, stage in enumerate(VC_STAGES):
                if i < stage_idx_cur:
                    bg, fg, fw, mk = "#1A4731", "#2ECC71", "600", "✓ "
                elif i == stage_idx_cur:
                    bg, fg, fw, mk = "#1A3A5C", "#5BA3D9", "700", "● "
                else:
                    bg, fg, fw, mk = "#1C2333", "#4A5568", "400", ""
                bl = "6px 0 0 6px" if i == 0 else "0"
                br = "0 6px 6px 0" if i == len(VC_STAGES) - 1 else "0"
                sep = "" if i == len(VC_STAGES) - 1 else "border-right:1px solid #0F1117;"
                cells += (
                    f'<div style="flex:1;text-align:center;padding:8px 4px;'
                    f'background:{bg};border-radius:{bl} {br};{sep}'
                    f'color:{fg};font-size:11px;font-weight:{fw};">'
                    f'{mk}{stage}</div>'
                )
            st.markdown(
                '<div style="display:flex;border-radius:6px;overflow:hidden;'
                'border:1px solid #2C3E50;margin-bottom:4px;">'
                + cells + '</div>',
                unsafe_allow_html=True
            )
            st.caption(f"**{cur_stage}** — {VC_STAGE_DESC.get(cur_stage, '')}")
        with stcol_sel:
            new_stage = st.selectbox(
                "Move to stage", VC_STAGES,
                index=stage_idx_cur,
                key=f"vc_stage_{selected_name}",
            )
            if new_stage != cur_stage:
                for ps in st.session_state.pipeline:
                    if ps["name"] == selected_name:
                        ps["vc_stage"] = new_stage
                st.rerun()

        st.divider()

        # ── ROW 1: Gauge + Qualifying ─────────────────────────────────────
        col_gauge, col_qual = st.columns([1, 2])

        with col_gauge:
            c1, c2 = st.columns([4, 1])
            with c1:
                st.subheader("Overall Score")
            with c2:
                with st.popover("?"):
                    st.markdown(
                        "<b>What is the Overall Score?</b><br><br>"
                        "A single number from <b>0 to 100</b> combining three evaluation layers:<br><br>"
                        "<table style='width:100%;border-collapse:collapse;font-size:12px;'>"
                        "<tr style='border-bottom:1px solid #3C4A5C;'>"
                        "<td style='padding:4px 6px;color:#7EB8F7;font-weight:700;'>Layer</td>"
                        "<td style='padding:4px 6px;color:#7EB8F7;font-weight:700;'>Weight</td>"
                        "<td style='padding:4px 6px;color:#7EB8F7;font-weight:700;'>Covers</td></tr>"
                        "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'>Qualifying</td><td style='padding:4px 6px;'>20%</td><td style='padding:4px 6px;'>Legal, funding, reference clients</td></tr>"
                        "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'>3Ts</td><td style='padding:4px 6px;'>30%</td><td style='padding:4px 6px;'>Team, traction, technology</td></tr>"
                        "<tr><td style='padding:4px 6px;'>6 Dimensions</td><td style='padding:4px 6px;'>50%</td><td style='padding:4px 6px;'>Strategic, technical, financial fit</td></tr>"
                        "</table><br>"
                        "<b>Decision zones:</b><br>"
                        "🟢 <b>65–100</b> → Proceed to Pilot<br>"
                        "🟡 <b>45–64</b> → Further Evaluation<br>"
                        "🔴 <b>0–44</b> → Decline<br><br>"
                        "<i>A high score can still be overridden by a single critical red flag — e.g. fewer than 3 months runway, IP dispute, or compliance issue.</i>",
                        unsafe_allow_html=True
                    )

            gauge_fig = charts.score_gauge(
                overall.get("overall", 50),
                overall.get("recommendation", "Further Evaluation"),
                overall.get("recommendation_color", "#F39C12")
            )
            st.plotly_chart(gauge_fig, use_container_width=True)
            st.markdown("**Score Breakdown:**")
            st.caption(
                f"Qualifying: {qualifying.get('qualifying_score', 0)}/100 (20%) "
                f"→ {overall.get('qualifying_contrib', 0):.1f} pts"
            )
            st.caption(
                f"3Ts avg: {overall.get('breakdown', {}).get('matchmaking_avg', 0):.2f}/5 (30%) "
                f"→ {overall.get('matchmaking_contrib', 0):.1f} pts"
            )
            st.caption(
                f"Six dimensions: {overall.get('breakdown', {}).get('selection_weighted', 0):.2f} (50%) "
                f"→ {overall.get('selection_contrib', 0):.1f} pts"
            )

        with col_qual:
            c1, c2 = st.columns([4, 1])
            with c1:
                st.subheader("Qualifying Checklist")
            with c2:
                with st.popover("?"):
                    st.markdown(
                        "<b>What is the Qualifying Checklist?</b><br><br>"
                        "Five <b>minimum requirements</b> that gate deeper evaluation:<br><br>"
                        "<table style='width:100%;border-collapse:collapse;font-size:12px;'>"
                        "<tr style='border-bottom:1px solid #3C4A5C;'>"
                        "<td style='padding:4px 6px;color:#7EB8F7;font-weight:700;'>Criterion</td>"
                        "<td style='padding:4px 6px;color:#7EB8F7;font-weight:700;'>What it checks</td></tr>"
                        "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'><b>Legal Entity</b></td><td style='padding:4px 6px;'>Formally registered as a company?</td></tr>"
                        "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'><b>Location</b></td><td style='padding:4px 6px;'>GDPR compliance feasible?</td></tr>"
                        "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'><b>Adequate Funding</b></td><td style='padding:4px 6px;'>Survives a 4–6 month pilot?</td></tr>"
                        "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'><b>Reference Clients</b></td><td style='padding:4px 6px;'>Proven with paying customers?</td></tr>"
                        "<tr><td style='padding:4px 6px;'><b>Problem-Solution Fit</b></td><td style='padding:4px 6px;'>Addresses Nexvia's stated challenge?</td></tr>"
                        "</table><br>"
                        "🟢 <b>Green</b> = Criterion clearly met<br>"
                        "🟡 <b>Amber</b> = Partially met — monitor closely<br>"
                        "🔴 <b>Red</b> = Not met — risk to resolve<br><br>"
                        "<i>Two or more Red flags → startup should be declined or placed on hold.</i>",
                        unsafe_allow_html=True
                    )

            if qualifying.get("criteria"):
                STATUS_CFG = {
                    "green": ("#2ECC71", "rgba(46,204,113,0.12)", "PASS"),
                    "amber": ("#F39C12", "rgba(243,156,18,0.12)",  "CHECK"),
                    "red":   ("#E74C3C", "rgba(231,76,60,0.12)",   "FAIL"),
                }
                rows_html = ""
                for ckey, crit in qualifying["criteria"].items():
                    s = crit["status"]
                    color, bg, badge = STATUS_CFG.get(s, STATUS_CFG["amber"])
                    rows_html += (
                        f'<tr style="border-bottom:1px solid #2C3E50;">'
                        f'<td style="padding:10px 14px;width:200px;vertical-align:top;">'
                        f'<div style="background:{bg};border-left:4px solid {color};'
                        f'border-radius:4px;padding:7px 10px;">'
                        f'<span style="color:{color};font-weight:700;font-size:10px;'
                        f'text-transform:uppercase;letter-spacing:1px;">{badge}</span>'
                        f'<br><span style="color:#FAFAFA;font-weight:600;font-size:13px;">'
                        f'{crit["label"]}</span></div></td>'
                        f'<td style="padding:10px 14px;color:#BDC3C7;font-size:13px;'
                        f'vertical-align:top;line-height:1.6;">'
                        f'{crit.get("note","")}</td></tr>'
                    )
                st.markdown(
                    f'<table style="width:100%;border-collapse:collapse;'
                    f'background:#1C2333;border-radius:8px;overflow:hidden;">'
                    f'{rows_html}</table>',
                    unsafe_allow_html=True
                )
                st.markdown("<br>", unsafe_allow_html=True)
                hard_fails = qualifying.get("hard_fails", [])
                if hard_fails:
                    st.error(f"Hard fails: {', '.join(hard_fails)} — must be resolved before pilot")
                else:
                    st.success(f"✓ {qualifying.get('pass_count', 0)}/5 qualifying criteria passed")

        st.divider()

        # ── ROW 2: Two Radars ─────────────────────────────────────────────
        col_r1, col_r2 = st.columns(2)

        with col_r1:
            c1, c2 = st.columns([4, 1])
            with c1:
                st.subheader("3Ts Matchmaking")
            with c2:
                with st.popover("?"):
                    st.markdown(
                        "<b>What are the 3Ts?</b><br><br>"
                        "A first-filter: <i>Is this startup real and ready?</i><br><br>"
                        "<table style='width:100%;border-collapse:collapse;font-size:12px;'>"
                        "<tr style='border-bottom:1px solid #3C4A5C;'>"
                        "<td style='padding:4px 6px;color:#7EB8F7;font-weight:700;'>Dimension</td>"
                        "<td style='padding:4px 6px;color:#7EB8F7;font-weight:700;'>What it measures</td></tr>"
                        "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'><b>Team</b></td><td style='padding:4px 6px;'>Founding expertise, domain knowledge, track record</td></tr>"
                        "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'><b>Traction</b></td><td style='padding:4px 6px;'>Paying customers, investor quality, growth proof</td></tr>"
                        "<tr><td style='padding:4px 6px;'><b>Technology</b></td><td style='padding:4px 6px;'>Product maturity, compatibility with Nexvia systems</td></tr>"
                        "</table><br>"
                        "<b>Scores (1–5):</b><br>"
                        "<b>5</b> = Exceptional &nbsp;|&nbsp; <b>4</b> = Strong &nbsp;|&nbsp; <b>3</b> = Acceptable<br>"
                        "<b>2</b> = Gap to resolve &nbsp;|&nbsp; <b>1</b> = Critical concern<br><br>"
                        "<i>Pilot-ready startups score 4–5 on all three. Score of 1 on Traction = automatic Decline.</i>",
                        unsafe_allow_html=True
                    )

            radar_3ts = charts.radar_chart(
                [{"name": selected_name, "scores": eval_scores}],
                dimensions=["team", "traction", "technology"],
                title="3Ts Matchmaking Assessment"
            )
            st.plotly_chart(radar_3ts, use_container_width=True)

        with col_r2:
            c1, c2 = st.columns([4, 1])
            with c1:
                st.subheader("Six-Dimension Selection")
            with c2:
                with st.popover("?"):
                    st.markdown(
                        "<b>What are the Six Dimensions?</b><br><br>"
                        "After the 3Ts filter, these assess <b>strategic fit</b> in detail:<br><br>"
                        "<table style='width:100%;border-collapse:collapse;font-size:12px;'>"
                        "<tr style='border-bottom:1px solid #3C4A5C;'>"
                        "<td style='padding:4px 6px;color:#7EB8F7;font-weight:700;'>Dimension</td>"
                        "<td style='padding:4px 6px;color:#7EB8F7;font-weight:700;'>Core question</td></tr>"
                        "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'><b>Desirability</b></td><td style='padding:4px 6px;'>Genuinely solves Nexvia's specific problem?</td></tr>"
                        "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'><b>Feasibility</b></td><td style='padding:4px 6px;'>Can Nexvia technically integrate it?</td></tr>"
                        "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'><b>Viability</b></td><td style='padding:4px 6px;'>Financially stable? Generates measurable value?</td></tr>"
                        "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'><b>Compatibility</b></td><td style='padding:4px 6px;'>Aligned long-term interests with Nexvia?</td></tr>"
                        "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'><b>Capability</b></td><td style='padding:4px 6px;'>Team has skills &amp; bandwidth for a pilot?</td></tr>"
                        "<tr><td style='padding:4px 6px;'><b>Contextuality</b></td><td style='padding:4px 6px;'>Legal, IP, GDPR, cybersecurity risks?</td></tr>"
                        "</table><br>"
                        "<b>Reading the radar:</b><br>"
                        "Large round polygon = strong across all dimensions<br>"
                        "Spiky shape = uneven — investigate gaps<br>"
                        "<i>Score of 1 on Contextuality = automatic Decline (compliance dealbreaker)</i>",
                        unsafe_allow_html=True
                    )

            radar_6d = charts.radar_chart(
                [{"name": selected_name, "scores": eval_scores}],
                dimensions=["desirability", "feasibility", "viability",
                             "compatibility", "capability", "contextuality"],
                title="Six-Dimension Selection Framework"
            )
            st.plotly_chart(radar_6d, use_container_width=True)

        st.divider()

        # ── ROW 3: Bar Chart + AI Reasoning ──────────────────────────────
        col_bar, col_reason = st.columns([1, 1])

        with col_bar:
            c1, c2 = st.columns([4, 1])
            with c1:
                st.subheader("Dimension Breakdown")
            with c2:
                with st.popover("?"):
                    st.markdown(
                        "<b>What does this bar chart show?</b><br><br>"
                        "All <b>9 scored dimensions</b> — three 3Ts + six selection dimensions.<br><br>"
                        "<b>Bar colour = score level:</b><br>"
                        "🟢 <b>Green</b> (4–5) = Strong — pilot-ready<br>"
                        "🟡 <b>Yellow</b> (3) = Acceptable / caution<br>"
                        "🟠 <b>Orange</b> (2) = Gap — needs attention<br>"
                        "🔴 <b>Red</b> (1) = Critical concern — blocks the pilot<br><br>"
                        "<b>Bar opacity = AI confidence:</b><br>"
                        "● Solid = High confidence (clear evidence)<br>"
                        "◕ Medium opacity = Medium (inferred from partial data)<br>"
                        "○ Faded = Low confidence (insufficient data; score defaults to 3)<br><br>"
                        "<b>Purple dashed line</b> = Acceptable threshold (score 3)<br><br>"
                        "<i>Any Red bar → investigate. Faded bar (○) → gather more data before deciding.</i>",
                        unsafe_allow_html=True
                    )

            bar_fig = charts.dimension_bar_chart(eval_scores)
            st.plotly_chart(bar_fig, use_container_width=True)

        with col_reason:
            st.subheader("AI Reasoning & Sources")
            st.markdown(
                "Each card shows what data the AI used, how confident it is, and its specific reasoning. "
                "You can **override any score** using the number input above each card."
            )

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
                "high": '<span class="conf-high">● high confidence</span>',
                "medium": '<span class="conf-medium">◕ medium confidence</span>',
                "low": '<span class="conf-low">○ low confidence</span>'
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

                new_score = st.number_input(
                    f"{section} · {dim_label}",
                    min_value=1, max_value=5, value=score, step=1,
                    key=f"override_{dim_key}_{selected_name}",
                    help=f"AI score: {score}/5\nSource: {source}\nReasoning: {reasoning}"
                )
                if new_score != score and not sel.get("is_demo"):
                    if st.session_state.get("evaluation_result"):
                        st.session_state.evaluation_result[dim_key]["score"] = new_score
                        st.session_state.evaluation_result[dim_key]["source"] += " [ANALYST OVERRIDE]"

                st.markdown(
                    f'<div class="score-card score-card-{color_cls}">'
                    f'<span class="source-tag">{source}</span>&nbsp;&nbsp;'
                    f'{CONF_HTML.get(conf, conf)}<br>'
                    f'<small>{reasoning}</small>'
                    f'</div>',
                    unsafe_allow_html=True
                )

        if eval_scores.get("framework_reference"):
            st.markdown(
                f'<p class="framework-cite">📚 {eval_scores["framework_reference"]}</p>',
                unsafe_allow_html=True
            )

        # ── AGENT DELIBERATION PANEL ──────────────────────────────────────
        agent_reports = sel.get("agent_reports", [])
        if not agent_reports and not sel.get("is_demo"):
            agent_reports = st.session_state.get("agent_reports", [])

        if agent_reports:
            st.divider()
            AGENT_BORDER = {
                "Innovation Scout":       "#3498DB",
                "Business Unit Director": "#2ECC71",
                "Risk & Compliance Officer": "#E74C3C",
                "CIO / Committee Chair":  "#F39C12",
            }
            with st.expander("🧑‍💼 Agent Deliberation — how the committee reached this decision",
                             expanded=False):
                st.markdown(
                    "Each row shows what one committee member assessed and their key conclusion. "
                    "The final recommendation is issued by the Committee Chair after reading all three reports."
                )
                for report in agent_reports:
                    border_color = AGENT_BORDER.get(report.get("role", ""), "#3498DB")
                    rec_line = ""
                    if report.get("recommendation"):
                        rec_color = REC_COLORS.get(report["recommendation"], "#F39C12")
                        rec_line = (
                            f'<br><span style="background:{rec_color};color:white;'
                            f'padding:2px 10px;border-radius:12px;font-size:12px;font-weight:700;">'
                            f'{report["recommendation"]}</span>'
                            f'<span style="font-size:12px;color:#BDC3C7;margin-left:8px;">'
                            f'{report.get("recommendation_reason","")}</span>'
                        )
                    st.markdown(
                        f'<div style="background:#1C2333;border-radius:10px;padding:14px 16px;'
                        f'margin:8px 0;border-left:4px solid {border_color};">'
                        f'<b style="font-size:15px;">{report.get("icon","")} {report.get("agent","")}</b>'
                        f'<span style="color:#7F8C8D;font-size:12px;margin-left:8px;">'
                        f'{report.get("role","")} &nbsp;·&nbsp; {report.get("dimensions","")}</span>'
                        f'<br><span style="font-size:13px;color:#BDC3C7;">{report.get("summary","")}</span>'
                        f'{rec_line}'
                        f'</div>',
                        unsafe_allow_html=True
                    )

        if st.session_state.show_raw_response and not sel.get("is_demo"):
            with st.expander("🔍 Raw AI Responses (Debug)"):
                raw = st.session_state.get("agent_reports", [])
                st.code(json.dumps(eval_scores, indent=2), language="json")

        st.divider()

        # ── PDF EXPORT ────────────────────────────────────────────────────
        st.subheader("Export Report")
        col_pdf, col_info = st.columns([1, 2])
        with col_pdf:
            if st.button("📄 Generate PDF Report", type="primary"):
                try:
                    pdf_bytes = pdf_export.generate_pdf_report(
                        startup=sel,
                        qualifying_result=qualifying,
                        overall_result=overall,
                        agent_reports=sel.get("agent_reports", []),
                        analyst_name="Ravi Chaudhary"
                    )
                    st.download_button(
                        label="⬇ Download PDF",
                        data=pdf_bytes,
                        file_name=f"VC_Evaluation_{selected_name.replace(' ', '_')}.pdf",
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
                "- Analyst name + date stamp\n"
                "*Ready for internal venture board presentation.*"
            )


# ─────────────────────────────────────────────────────────────────────────────
# TAB 2: PIPELINE
# ─────────────────────────────────────────────────────────────────────────────
with tab2:
    c1, c2 = st.columns([6, 1])
    with c1:
        st.subheader(f"Evaluation Pipeline — {len(pipeline)} startup(s)")
    with c2:
        with st.popover("?"):
            st.markdown(
                "<b>What is the Evaluation Pipeline?</b><br><br>"
                "Your workspace for <b>managing and comparing multiple startups</b> evaluated against the same or similar problems.<br><br>"
                "Shows all evaluated startups, their composite scores, and recommendation status.<br><br>"
                "<b>Why compare multiple startups?</b><br>"
                "When Nexvia has a problem, there are often several candidates. The pipeline helps you:<br>"
                "• <b>Rank</b> candidates against each other<br>"
                "• <b>Identify patterns</b> — which dimensions consistently score low?<br>"
                "• <b>Build a shortlist</b> for pilot engagement<br><br>"
                "<b>How to add more startups:</b><br>"
                "Fill in the sidebar and click <b>🤖 Evaluate with AI</b>. Each startup appears here automatically.<br><br>"
                "⭐ starred = pre-loaded demo &nbsp;·&nbsp; ✓ = your own evaluation",
                unsafe_allow_html=True
            )

    if not pipeline:
        st.info("No startups in pipeline yet. Add startups using the sidebar.")
    else:
        col_funnel, col_scatter = st.columns(2)

        with col_funnel:
            c1, c2 = st.columns([4, 1])
            with c1:
                st.markdown("#### Pipeline Funnel")
            with c2:
                with st.popover("?"):
                    st.markdown(
                        "<b>What does the funnel show?</b><br><br>"
                        "How many startups are at each stage:<br><br>"
                        "1. <b>All Startups</b> — total evaluated<br>"
                        "2. <b>Further Evaluation</b> — need more diligence before decision<br>"
                        "3. <b>Proceed to Pilot</b> — cleared for a paid pilot engagement<br><br>"
                        "<b>What is a healthy funnel?</b><br>"
                        "A typical process yields <b>20–30%</b> of evaluated startups cleared for pilot.<br><br>"
                        "<i>If everything sits in 'Further Evaluation', consider tightening initial filters or gathering more data per startup.</i>",
                        unsafe_allow_html=True
                    )
            funnel_fig = charts.pipeline_funnel(pipeline)
            st.plotly_chart(funnel_fig, use_container_width=True)

        with col_scatter:
            if len(pipeline) >= 2:
                c1, c2 = st.columns([4, 1])
                with c1:
                    st.markdown("#### Desirability vs Viability")
                with c2:
                    with st.popover("?"):
                        st.markdown(
                            "<b>What does this bubble chart show?</b><br><br>"
                            "Each <b>bubble</b> is one startup plotted on two key dimensions:<br><br>"
                            "• <b>X-axis (Viability)</b> — Financially stable? Generates measurable value?<br>"
                            "• <b>Y-axis (Desirability)</b> — Genuinely solves Nexvia's stated problem?<br>"
                            "• <b>Bubble size</b> — Overall composite score (bigger = stronger)<br>"
                            "• <b>Color</b> — 🟢 Proceed &nbsp;·&nbsp; 🟡 Further Evaluation &nbsp;·&nbsp; 🔴 Decline<br><br>"
                            "<b>Where should a startup sit?</b><br>"
                            "Top-right = high desirability + high viability → best candidates<br>"
                            "Top-left = solution fits but startup may not survive → risky<br>"
                            "Bottom-right = financially strong but wrong problem fit<br>"
                            "Bottom-left = weak on both → decline",
                            unsafe_allow_html=True
                        )
                scatter_fig = charts.comparison_scatter(pipeline)
                st.plotly_chart(scatter_fig, use_container_width=True)
            else:
                st.info("Evaluate at least 2 startups to see the comparison chart.")

        if len(pipeline) >= 2:
            c1, c2 = st.columns([6, 1])
            with c1:
                st.subheader("Multi-Startup Radar Comparison")
            with c2:
                with st.popover("?"):
                    st.markdown(
                        "<b>What does this radar show?</b><br><br>"
                        "All evaluated startups <b>overlaid on the same six-dimension radar</b> for simultaneous visual comparison.<br><br>"
                        "<b>How to read it:</b><br>"
                        "• Each startup = one colored polygon<br>"
                        "• <b>Larger, rounder polygon</b> = stronger across all six dimensions<br>"
                        "• <b>Spiky polygon</b> = uneven — strong in some areas, gaps in others<br>"
                        "• <b>Overlapping areas</b> = multiple startups with similar scores<br><br>"
                        "<b>Use this to:</b><br>"
                        "• Identify which startup is consistently stronger<br>"
                        "• Spot dimensions where all startups are weak (market gap signal)<br>"
                        "• Choose between similar candidates by seeing who leads in your priority dimension",
                        unsafe_allow_html=True
                    )
            radar_all = charts.radar_chart(
                [{"name": s["name"], "scores": s["ai_scores"]} for s in pipeline],
                dimensions=["desirability", "feasibility", "viability",
                             "compatibility", "capability", "contextuality"],
                title="All Startups — Six-Dimension Overlay"
            )
            st.plotly_chart(radar_all, use_container_width=True)

        st.subheader("Startup Summary Table")
        table_data = []
        for s in pipeline:
            ai = s.get("ai_scores", {})
            table_data.append({
                "Startup": ("⭐ " if s.get("is_demo") else "✓ ") + s["name"],
                "Recommendation": REC_ICONS.get(s.get("recommendation"), "⚪") + " " +
                                   s.get("recommendation", "Unknown"),
                "Overall": f"{s.get('overall_score', 0):.0f}/100",
                "Stage": s.get("funding_stage", ""),
                "HQ": s.get("hq_location", ""),
                "VC Stage": s.get("vc_stage", "Assessment"),
                "Desir.": ai.get("desirability", {}).get("score", "-"),
                "Feasib.": ai.get("feasibility", {}).get("score", "-"),
                "Viab.": ai.get("viability", {}).get("score", "-"),
                "Team": ai.get("team", {}).get("score", "-"),
                "Traction": ai.get("traction", {}).get("score", "-"),
                "Tech.": ai.get("technology", {}).get("score", "-"),
            })
        st.dataframe(pd.DataFrame(table_data), use_container_width=True, hide_index=True)

        removable = [s for s in pipeline if not s.get("is_demo")]
        if removable:
            st.subheader("Manage Pipeline")
            remove_cols = st.columns(min(len(removable), 4))
            for i, s in enumerate(removable):
                with remove_cols[i % 4]:
                    if st.button(f"🗑 Remove {s['name']}", key=f"remove_{s['name']}"):
                        remove_from_pipeline(s["name"])
                        st.rerun()


# ─────────────────────────────────────────────────────────────────────────────
# TAB 3: UNIT KPIs
# ─────────────────────────────────────────────────────────────────────────────
with tab3:
    c1, c2 = st.columns([6, 1])
    with c1:
        st.subheader("Venture Client Unit — KPI Dashboard")
    with c2:
        with st.popover("?"):
            st.markdown(
                "<b>What are these KPIs for?</b><br><br>"
                "These metrics track the <b>health of your entire evaluation process</b> — not just individual startups.<br><br>"
                "<table style='width:100%;border-collapse:collapse;font-size:12px;'>"
                "<tr style='border-bottom:1px solid #3C4A5C;'>"
                "<td style='padding:4px 6px;color:#7EB8F7;font-weight:700;'>KPI</td>"
                "<td style='padding:4px 6px;color:#7EB8F7;font-weight:700;'>What it tells you</td></tr>"
                "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'><b>Total in Pipeline</b></td><td style='padding:4px 6px;'>How active is your scouting?</td></tr>"
                "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'><b>Proceed to Pilot</b></td><td style='padding:4px 6px;'>Primary output of evaluation work</td></tr>"
                "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'><b>Avg Overall Score</b></td><td style='padding:4px 6px;'>Average quality of evaluated startups</td></tr>"
                "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'><b>Conversion Rate</b></td><td style='padding:4px 6px;'>% cleared for pilot</td></tr>"
                "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'><b>Further Evaluation</b></td><td style='padding:4px 6px;'>Pending a decision</td></tr>"
                "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'><b>Declined</b></td><td style='padding:4px 6px;'>Rejected startups</td></tr>"
                "<tr style='border-bottom:1px solid #2C3E50;'><td style='padding:4px 6px;'><b>Avg Desirability</b></td><td style='padding:4px 6px;'>Avg problem-solution fit across startups</td></tr>"
                "<tr><td style='padding:4px 6px;'><b>Avg Viability</b></td><td style='padding:4px 6px;'>Avg financial stability of startups</td></tr>"
                "</table><br>"
                "<b>Industry benchmark:</b> A pilot conversion rate of <b>20–30%</b> is healthy for an early-stage unit.",
                unsafe_allow_html=True
            )

    kpis = charts.kpi_dashboard(pipeline)
    if not kpis:
        st.info("Add startups to see KPI metrics.")
    else:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total in Pipeline", kpis["total_in_pipeline"],
                      help="Number of startups currently under evaluation")
        with col2:
            st.metric("Proceed to Pilot", kpis["proceed_count"],
                      help="Startups cleared for a paid pilot engagement with Nexvia")
        with col3:
            st.metric("Avg Overall Score", f"{kpis['avg_overall_score']}/100",
                      help="Average composite score across all evaluated startups")
        with col4:
            st.metric("Pilot Conversion Rate", f"{kpis['conversion_rate']}%",
                      help="Percentage of evaluated startups cleared for pilot")

        col5, col6, col7, col8 = st.columns(4)
        with col5:
            st.metric("Further Evaluation", kpis["further_eval_count"],
                      help="Startups requiring additional diligence before a decision")
        with col6:
            st.metric("Declined", kpis["decline_count"],
                      help="Startups that did not meet qualifying criteria")
        with col7:
            st.metric("Avg Desirability", f"{kpis['avg_desirability']}/5",
                      help="Average score on problem-solution fit across all startups")
        with col8:
            st.metric("Avg Viability", f"{kpis['avg_viability']}/5",
                      help="Average financial health score across all startups")

        st.divider()
        st.markdown("""
### Understanding These Metrics

| KPI | Category | What to watch for |
|-----|----------|--------------------|
| Total in Pipeline | Activity | Growing pipeline = active scouting |
| Proceed to Pilot | Business Impact | Primary output — aim for meaningful volume |
| Pilot Conversion Rate | Business Impact | Below 10% = filtering issue · Above 40% = standards may be too low |
| Avg Desirability | Problem-Solution Fit | Below 3 = startups are not solving the right problem |
| Avg Viability | Financial Health | Below 3 = pipeline skews toward financially fragile startups |

**Industry benchmark:** A conversion rate of **20–30%** from evaluation to pilot is considered healthy.
BSH Startup Kitchen reports approximately **40% adoption rate** from pilots to full-scale deployment.
        """)


# ─────────────────────────────────────────────────────────────────────────────
# TAB 4: VC PROCESS
# ─────────────────────────────────────────────────────────────────────────────
with tab4:
    st.markdown("## The 5-Stage Venture Client Process")
    st.markdown(
        "Venture Clienting is a structured methodology for corporations to engage startups "
        "as paying customers — accessing innovation faster than traditional corporate R&D or "
        "venture capital approaches. The process follows five sequential stages: "
        "**Discovery → Assessment → Buy → Pilot → Adoption**."
    )
    st.markdown(
        '<p class="framework-cite">📚 Based on: Gutmann, Greiss &amp; Hüttenhein (2024). '
        '<em>Venture Clienting</em>. Kogan Page.</p>',
        unsafe_allow_html=True
    )
    st.divider()

    # Visual overview row
    STAGE_HEX = ["#3498DB", "#2ECC71", "#F39C12", "#9B59B6", "#1ABC9C"]
    STAGE_ICONS = ["🔍", "📊", "📝", "🚀", "🌱"]
    ov_cells = ""
    for i, (stage, color, icon) in enumerate(zip(VC_STAGES, STAGE_HEX, STAGE_ICONS)):
        arrow = (
            '<div style="flex:0;align-self:center;color:#4A5568;font-size:18px;'
            'padding:0 4px;">→</div>'
        ) if i < len(VC_STAGES) - 1 else ""
        ov_cells += (
            f'<div style="flex:1;text-align:center;">'
            f'<div style="background:{color};border-radius:50%;width:44px;height:44px;'
            f'display:flex;align-items:center;justify-content:center;font-size:20px;'
            f'margin:0 auto 6px auto;">{icon}</div>'
            f'<div style="font-size:12px;font-weight:700;color:{color};">{stage}</div>'
            f'<div style="font-size:10px;color:#7F8C8D;margin-top:2px;">Stage 0{i+1}</div>'
            f'</div>' + arrow
        )
    st.markdown(
        f'<div style="display:flex;align-items:flex-start;gap:0;padding:20px 16px;'
        f'background:#1C2333;border-radius:10px;margin:0 0 20px 0;">{ov_cells}</div>',
        unsafe_allow_html=True
    )

    # Stage detail cards
    STAGE_DETAIL = [
        {
            "num": "01", "name": "Discovery", "icon": "🔍", "color": "#3498DB",
            "description": "Identify and source startups relevant to a specific corporate problem.",
            "activities": [
                "Define the problem clearly with the internal business unit",
                "Map the startup ecosystem: accelerators, databases, events, referrals",
                "Screen inbound referrals and outbound scouting results",
                "Build a longlist of 10–20 relevant candidates",
            ],
            "dashboard_role": (
                "Scouting happens before a startup enters this tool. The problem statement "
                "you define in the sidebar is the primary output of a well-run Discovery phase."
            ),
        },
        {
            "num": "02", "name": "Assessment", "icon": "📊", "color": "#2ECC71",
            "description": (
                "Evaluate each startup's readiness using a structured framework — "
                "qualifying checklist, 3Ts matchmaking, and six-dimension selection scoring."
            ),
            "activities": [
                "Run the 5-point qualifying checklist (legal entity, location, funding, reference clients, fit)",
                "Score Team, Traction, and Technology (3Ts) via the AI committee",
                "Score six strategic dimensions: Desirability, Feasibility, Viability, Compatibility, Capability, Contextuality",
                "Generate a weighted composite score (0–100) and a recommendation",
                "Produce a PDF evaluation report for the venture board",
            ],
            "dashboard_role": (
                "This is the core use case of this dashboard. The Evaluate Startup tab "
                "covers Assessment end-to-end — from data entry through AI scoring to PDF export."
            ),
        },
        {
            "num": "03", "name": "Buy", "icon": "📝", "color": "#F39C12",
            "description": "Execute formal procurement and sign a pilot agreement with the chosen startup.",
            "activities": [
                "Legal and compliance review: IP ownership, liability, data clauses",
                "GDPR and data processing agreement where applicable",
                "Define pilot scope, budget, success KPIs, and timeline in writing",
                "Issue purchase order and onboard startup into internal procurement systems",
            ],
            "dashboard_role": (
                "The qualifying checklist data (legal entity, HQ location, GDPR zone) and "
                "the AI scoring PDF report directly support the procurement team's due diligence."
            ),
        },
        {
            "num": "04", "name": "Pilot", "icon": "🚀", "color": "#9B59B6",
            "description": "Run a time-boxed proof-of-concept (typically 4–6 months) with defined success criteria.",
            "activities": [
                "Assign an internal champion responsible for the pilot outcome",
                "Integrate the startup's solution into a controlled production environment",
                "Track KPIs defined in the pilot agreement at regular checkpoints",
                "Conduct mid-pilot review and final go/no-go decision meeting",
            ],
            "dashboard_role": (
                "Mark startups as 'Pilot' in the stage tracker (Evaluate Startup tab) to track "
                "which startups are in active pilots. The evaluation PDF serves as the pilot kickoff brief."
            ),
        },
        {
            "num": "05", "name": "Adoption", "icon": "🌱", "color": "#1ABC9C",
            "description": "Scale the validated solution from pilot to full production deployment.",
            "activities": [
                "Review pilot KPI results against defined success criteria",
                "Build internal business case for full-scale rollout",
                "Negotiate commercial and licensing terms for scale-up",
                "Consider strategic partnership or minority equity stake if applicable",
            ],
            "dashboard_role": (
                "Mark startups as 'Adoption' in the stage tracker. The Pipeline KPI tab shows "
                "your conversion funnel across all five stages — active pipeline health at a glance."
            ),
        },
    ]

    for detail in STAGE_DETAIL:
        expanded = detail["name"] == "Assessment"
        with st.expander(
            f"{detail['icon']}  Stage {detail['num']} — **{detail['name']}**",
            expanded=expanded
        ):
            dc1, dc2 = st.columns([2, 1])
            with dc1:
                st.markdown(f"**{detail['description']}**")
                st.markdown("**Key activities:**")
                for act in detail["activities"]:
                    st.markdown(f"- {act}")
            with dc2:
                st.markdown(
                    f'<div style="background:#1C2333;border-radius:8px;padding:12px 14px;'
                    f'border-left:4px solid {detail["color"]};">'
                    f'<p style="color:{detail["color"]};font-size:12px;font-weight:700;'
                    f'text-transform:uppercase;letter-spacing:1px;margin:0 0 8px 0;">'
                    f'Dashboard Role</p>'
                    f'<p style="color:#BDC3C7;font-size:13px;line-height:1.6;margin:0;">'
                    f'{detail["dashboard_role"]}</p>'
                    f'</div>',
                    unsafe_allow_html=True
                )

    st.divider()
    st.markdown("### Where this dashboard fits in the process")
    st.markdown("""
| Stage | This tool's role | Coverage |
|---|---|---|
| Discovery | Define the problem statement (sidebar input) | Partial |
| **Assessment** | **Full evaluation: qualifying + AI scoring + PDF report** | **Full** |
| Buy | Qualifying data + evaluation PDF support procurement | Partial |
| Pilot | Stage tracking in the pipeline view | Minimal |
| Adoption | Pipeline KPI funnel tracking | Minimal |

*This tool is purpose-built for Assessment — the most analytically intensive stage of the Venture Client process.*
    """)


# ─────────────────────────────────────────────────────────────────────────────
# FOOTER — single line book credit
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<p style='text-align:center;font-size:11px;color:#555;'>"
    "Methodology based on: Gutmann, Greiss &amp; Hüttenhein (2024). "
    "<em>Venture Clienting</em>. Kogan Page."
    "</p>",
    unsafe_allow_html=True
)
