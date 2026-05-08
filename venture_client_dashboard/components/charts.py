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

        # Build rgba fill color from hex
        hex_color = color.lstrip("#")
        r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        fill_color = f"rgba({r},{g},{b},0.15)"

        fig.add_trace(go.Scatterpolar(
            r=scores_closed,
            theta=labels_closed,
            fill="toself",
            name=startup["name"],
            line=dict(color=color, width=2),
            fillcolor=fill_color,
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


def _hex_rgba(hex_color: str, alpha: float) -> str:
    """Convert #RRGGBB + alpha to rgba() string for per-bar Plotly colours."""
    r, g, b = int(hex_color[1:3], 16), int(hex_color[3:5], 16), int(hex_color[5:7], 16)
    return f"rgba({r},{g},{b},{alpha})"


def dimension_bar_chart(ai_scores: dict) -> go.Figure:
    """
    Horizontal bar chart showing all 9 scored dimensions.

    Colour encodes SCORE level (intuitive traffic-light scale):
      Green  (4-5) = Strong
      Yellow (3)   = Acceptable
      Orange (2)   = Gap / needs attention
      Red    (1)   = Critical concern

    Opacity encodes CONFIDENCE (how certain the AI was):
      Solid  = high confidence
      Medium = medium confidence
      Faded  = low confidence / insufficient data

    Threshold line is purple — distinct from all bar colours.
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

    # Score → base colour (no blue — yellow for neutral is more intuitive)
    SCORE_COLOR = {
        5: "#2ECC71",   # bright green
        4: "#2ECC71",   # bright green
        3: "#F1C40F",   # yellow  ← was BLUE; yellow reads as "caution/acceptable"
        2: "#E67E22",   # orange  ← was AMBER; clear step below yellow
        1: "#E74C3C",   # red
    }
    # Confidence → opacity (dimming faded = uncertain data)
    CONF_ALPHA = {"high": 0.95, "medium": 0.65, "low": 0.35}

    THRESHOLD_COLOR = "#9B59B6"   # purple — used nowhere else in the chart

    dims = [d for d in DIMENSION_ORDER if d in ai_scores]
    scores = [ai_scores[d]["score"] for d in dims]
    labels = [LABELS[d] for d in dims]
    confidences = [ai_scores[d].get("confidence", "low") for d in dims]

    # Build per-bar rgba colours
    bar_colors = [
        _hex_rgba(SCORE_COLOR.get(s, "#F1C40F"), CONF_ALPHA.get(c, 0.35))
        for s, c in zip(scores, confidences)
    ]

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
        width=0.65,
        showlegend=False,
    ))

    # Max reference line (faint grid tick at 5)
    fig.add_vline(x=5, line_dash="dot", line_color=GRID, line_width=1)

    # Acceptable threshold — purple, annotation placed BELOW the chart area
    fig.add_vline(
        x=3,
        line_dash="dash",
        line_color=THRESHOLD_COLOR,
        line_width=1.5,
    )
    fig.add_annotation(
        x=3, xref="x",
        y=0, yref="paper",
        text="▲ Acceptable threshold (3)",
        font=dict(color=THRESHOLD_COLOR, size=10),
        showarrow=False,
        yanchor="top",
        yshift=-6,
        bgcolor=BG,
        borderpad=2,
    )

    # Score colour legend — small coloured squares as annotations in top-right corner
    legend_items = [
        ("#2ECC71", "4–5  Strong"),
        ("#F1C40F", "3    Acceptable"),
        ("#E67E22", "2    Gap"),
        ("#E74C3C", "1    Critical"),
    ]
    for i, (color, label) in enumerate(legend_items):
        fig.add_annotation(
            x=5.25, xref="x",
            y=1 - i * 0.12, yref="paper",
            text=f"<b style='color:{color}'>■</b> {label}",
            font=dict(color=TEXT, size=10),
            showarrow=False,
            xanchor="left",
            yanchor="middle",
            align="left",
        )

    # Confidence legend below score legend
    conf_items = [
        (0.95, "● High confidence"),
        (0.65, "◕ Medium confidence"),
        (0.35, "○ Low / no data"),
    ]
    for i, (alpha, clabel) in enumerate(conf_items):
        fig.add_annotation(
            x=5.25, xref="x",
            y=0.48 - i * 0.12, yref="paper",
            text=f"<span style='opacity:{alpha}'>▰</span> {clabel}",
            font=dict(color="#BDC3C7", size=10),
            showarrow=False,
            xanchor="left",
            yanchor="middle",
            align="left",
        )

    fig.update_layout(
        title=dict(
            text="Dimension Scores — colour = score level · opacity = AI confidence",
            font=dict(size=13, color=TEXT)
        ),
        xaxis=dict(
            range=[0, 7.5],
            showgrid=True, gridcolor=GRID,
            tickvals=[1, 2, 3, 4, 5],
            ticktext=["1<br>Critical", "2<br>Gap", "3<br>Acceptable", "4<br>Strong", "5<br>Exceptional"],
            tickfont=dict(color=TEXT, size=10),
        ),
        yaxis=dict(tickfont=dict(color=TEXT, size=11)),
        paper_bgcolor=BG,
        plot_bgcolor=BG,
        font=dict(color=TEXT),
        height=480,
        margin=dict(t=50, b=55, l=200, r=160),
        bargap=0.28,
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
