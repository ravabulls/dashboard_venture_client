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
        "active_tab": 0,
        "max_tokens": 2000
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
