"""Think9 Feedback & Quality Hub - Streamlit demo dashboard."""

from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.models import AlertStatus, Severity
from src.pipeline import load_processed, run_pipeline, save_alerts
from src.seed import BRANDS

st.set_page_config(
    page_title="Think9 Feedback Hub",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Professional slate / navy palette
SEVERITY_COLOR = {
    "critical": "#B91C1C",
    "high": "#C2410C",
    "medium": "#A16207",
    "low": "#475569",
    "positive": "#15803D",
}

CATEGORY_LABELS = {
    "quality_defect": "Quality",
    "packaging": "Packaging",
    "shipping_fulfillment": "Shipping",
    "formula_taste": "Formula",
    "ingredients_safety": "Safety",
    "pricing": "Pricing",
    "support_experience": "Support",
    "growth_hook": "Growth hook",
    "praise": "Praise",
    "other": "Other",
}

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;500;600;700&family=Source+Serif+4:opsz,wght@8..60,560;8..60,650&display=swap');

      :root {
        --ink: #0F172A;
        --muted: #64748B;
        --line: #E2E8F0;
        --surface: #FFFFFF;
        --wash: #F5F7FA;
        --accent: #1B4D6E;
        --accent-soft: #E8F1F6;
      }

      html, body, [class*="css"] {
        font-family: 'Source Sans 3', system-ui, sans-serif;
        color: var(--ink);
      }

      h1, h2, h3 {
        font-family: 'Source Serif 4', Georgia, serif !important;
        letter-spacing: -0.02em;
        font-weight: 600 !important;
        color: var(--ink) !important;
      }

      .stApp {
        background: var(--wash);
      }

      [data-testid="stHeader"] { background: transparent; }
      #MainMenu, footer { visibility: hidden; }
      .block-container {
        padding-top: 1.75rem;
        padding-bottom: 3rem;
        max-width: 1120px;
      }

      /* Sidebar */
      [data-testid="stSidebar"] {
        background: #0F172A;
        border-right: none;
      }
      [data-testid="stSidebar"] * { color: #E2E8F0 !important; }
      [data-testid="stSidebar"] .stCaption,
      [data-testid="stSidebar"] label {
        color: #94A3B8 !important;
      }
      [data-testid="stSidebar"] [data-baseweb="select"] > div {
        background: #1E293B !important;
        border-color: #334155 !important;
        border-radius: 4px !important;
      }
      [data-testid="stSidebar"] [data-baseweb="tag"] {
        background: #1B4D6E !important;
        border-color: transparent !important;
        border-radius: 4px !important;
      }
      [data-testid="stSidebar"] [data-baseweb="tag"] span {
        color: #F8FAFC !important;
      }
      [data-testid="stSidebar"] hr {
        border-color: #1E293B !important;
        margin: 1.25rem 0;
      }
      [data-testid="stSidebar"] .stButton > button {
        background: #1B4D6E;
        color: #FFFFFF !important;
        border: none;
        border-radius: 4px;
        font-weight: 600;
      }
      [data-testid="stSidebar"] .stButton > button:hover {
        background: #163E58;
        color: #FFFFFF !important;
      }
      [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
        font-weight: 600;
      }

      /* Hero */
      .hero {
        margin: 0 0 1.5rem;
        padding: 0 0 1.25rem;
        border-bottom: 1px solid var(--line);
      }
      .hero-kicker {
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: var(--accent);
        margin-bottom: 0.5rem;
      }
      .hero-title {
        font-family: 'Source Serif 4', Georgia, serif;
        font-size: 2.2rem;
        line-height: 1.2;
        color: var(--ink);
        margin: 0;
      }
      .hero-sub {
        margin: 0.6rem 0 0;
        max-width: 34rem;
        color: var(--muted);
        font-size: 1.05rem;
        line-height: 1.55;
      }

      /* Tabs */
      .stTabs [data-baseweb="tab-list"] {
        gap: 0;
        border-bottom: 1px solid var(--line);
        background: transparent;
      }
      .stTabs [data-baseweb="tab"] {
        padding: 0.75rem 1rem;
        color: var(--muted);
        font-weight: 500;
      }
      .stTabs [aria-selected="true"] {
        color: var(--ink) !important;
        border-bottom: 2px solid var(--accent) !important;
      }
      .stTabs [data-baseweb="tab-highlight"],
      .stTabs [data-baseweb="tab-border"] { display: none; }

      /* Stats */
      .stats {
        display: grid;
        grid-template-columns: repeat(5, 1fr);
        gap: 0;
        margin: 0.15rem 0 1.5rem;
        border: 1px solid var(--line);
        background: var(--surface);
        border-radius: 6px;
        overflow: hidden;
      }
      .stat {
        padding: 1rem 1.1rem;
        border-right: 1px solid var(--line);
      }
      .stat:last-child { border-right: none; }
      @media (max-width: 900px) {
        .stats { grid-template-columns: repeat(2, 1fr); }
        .stat { border-bottom: 1px solid var(--line); }
        .hero-title { font-size: 1.75rem; }
      }
      .stat .label {
        font-size: 0.7rem;
        font-weight: 600;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: var(--muted);
        margin-bottom: 0.35rem;
      }
      .stat .value {
        font-family: 'Source Serif 4', Georgia, serif;
        font-size: 1.75rem;
        line-height: 1;
        color: var(--ink);
      }

      .section-label {
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--muted);
        margin: 0.4rem 0 0.8rem;
      }

      .row {
        background: var(--surface);
        border-bottom: 1px solid var(--line);
        padding: 1rem 0.15rem;
      }
      .row:first-of-type { border-top: 1px solid var(--line); }
      .row-meta {
        font-size: 0.8rem;
        color: var(--muted);
        margin-bottom: 0.3rem;
      }
      .row-title {
        font-weight: 600;
        color: var(--ink);
        margin-bottom: 0.25rem;
      }
      .row-body {
        color: #334155;
        line-height: 1.5;
        margin-bottom: 0.35rem;
      }

      .sev {
        display: inline-block;
        font-size: 0.66rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        padding: 0.15rem 0.45rem;
        margin-right: 0.4rem;
        border-radius: 3px;
      }
      .sev-critical { color: #991B1B; background: #FEE2E2; }
      .sev-high { color: #9A3412; background: #FFEDD5; }
      .sev-medium { color: #854D0E; background: #FEF9C3; }
      .sev-low { color: #334155; background: #E2E8F0; }
      .sev-positive { color: #166534; background: #DCFCE7; }

      .tag-cross {
        font-size: 0.66rem;
        font-weight: 700;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        color: var(--accent);
        background: var(--accent-soft);
        padding: 0.15rem 0.45rem;
        border-radius: 3px;
      }

      .intro {
        color: var(--muted);
        margin: 0 0 1.15rem;
        max-width: 38rem;
        line-height: 1.55;
        font-size: 0.98rem;
      }

      div[data-testid="stDataFrame"],
      div[data-testid="stDataFrameResizable"] {
        border: 1px solid var(--line);
        background: var(--surface);
        border-radius: 6px;
        overflow: auto !important;
      }
      /* Keep glide grid scrollable inside fixed-height frames */
      div[data-testid="stDataFrame"] [data-testid="stDataFrameGlideDataEditor"],
      div[data-testid="stDataFrameResizable"] > div {
        overflow: auto !important;
      }

      .stButton > button[kind="primary"] {
        background: #1B4D6E;
        border: none;
        border-radius: 4px;
      }
      .stButton > button[kind="secondary"] {
        border-radius: 4px;
        border: 1px solid var(--line);
      }

      /* Soften expander chrome without clipping nested tables */
      [data-testid="stExpander"] {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: 6px;
        margin-bottom: 0.55rem;
        overflow: visible !important;
      }
      [data-testid="stExpander"] details,
      [data-testid="stExpander"] [data-testid="stExpanderDetails"] {
        overflow: visible !important;
      }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def get_data(run_id: int):
    classified, themes, alerts = load_processed()
    return classified, themes, alerts


def to_df(classified):
    return pd.DataFrame(
        [
            {
                "id": c.feedback_id,
                "brand": c.brand,
                "sku": c.sku,
                "channel": c.channel.value.replace("_", " "),
                "rating": c.rating,
                "category": c.category.value,
                "category_label": CATEGORY_LABELS.get(c.category.value, c.category.value),
                "severity": c.severity.value,
                "sentiment": c.sentiment,
                "growth_hook": c.is_growth_hook,
                "summary": c.summary,
                "action": c.suggested_action,
                "text": c.text,
                "created_at": c.created_at,
                "classifier": c.classifier,
            }
            for c in classified
        ]
    )


def chart_layout(
    fig: go.Figure,
    height: int = 300,
    *,
    horizontal: bool = False,
) -> go.Figure:
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Source Sans 3, sans-serif", color="#64748B", size=12),
        margin=dict(t=28, b=16, l=88 if horizontal else 8, r=8),
        height=height,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(size=11)),
        bargap=0.35,
    )
    if horizontal:
        fig.update_xaxes(showgrid=True, gridcolor="#EEF2F7", zeroline=False, title=None)
        fig.update_yaxes(showgrid=False, linecolor="#E2E8F0", title=None, automargin=True)
    else:
        fig.update_xaxes(showgrid=False, linecolor="#E2E8F0", tickangle=0, title=None, automargin=True)
        fig.update_yaxes(showgrid=True, gridcolor="#EEF2F7", zeroline=False, title=None)
    return fig


def sev_badge(severity: str) -> str:
    return f'<span class="sev sev-{severity}">{severity}</span>'


def main():
    if "run_id" not in st.session_state:
        st.session_state.run_id = 0
    if "alerts_override" not in st.session_state:
        st.session_state.alerts_override = None

    with st.sidebar:
        st.markdown("##### Filters")
        brand_filter = st.multiselect(
            "Brands",
            options=list(BRANDS.keys()),
            default=list(BRANDS.keys()),
        )
        severity_filter = st.multiselect(
            "Severity",
            options=[s.value for s in Severity],
            default=[s.value for s in Severity],
        )
        st.divider()
        st.markdown("##### Pipeline")
        use_llm = st.toggle("OpenAI classify", value=False)
        if st.button("Re-run", use_container_width=True):
            with st.spinner("Running pipeline..."):
                run_pipeline(use_llm=use_llm)
                st.session_state.run_id += 1
                st.session_state.alerts_override = None
                get_data.clear()
            st.rerun()
        st.caption("Works offline without an API key.")

    classified, themes, alerts = get_data(st.session_state.run_id)
    if st.session_state.alerts_override is not None:
        alerts = st.session_state.alerts_override

    df = to_df(classified)
    if brand_filter:
        df = df[df["brand"].isin(brand_filter)]
    if severity_filter:
        df = df[df["severity"].isin(severity_filter)]

    st.markdown(
        """
        <div class="hero">
          <div class="hero-kicker">Think9</div>
          <h1 class="hero-title">Feedback &amp; Quality Hub</h1>
          <p class="hero-sub">One place to triage customer feedback across all brands. Classify issues, find shared themes, and approve alerts before teams are notified.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    pending = sum(1 for a in alerts if a.status == AlertStatus.PENDING)
    critical = len(df[df["severity"].isin(["critical", "high"])]) if len(df) else 0
    growth = int(df["growth_hook"].sum()) if len(df) else 0
    cross = sum(
        1
        for t in themes
        if t.cross_brand and any(b in brand_filter for b in t.brands_affected)
    )

    st.markdown(
        f"""
        <div class="stats">
          <div class="stat"><div class="label">Ingested</div><div class="value">{len(df)}</div></div>
          <div class="stat"><div class="label">High / critical</div><div class="value">{critical}</div></div>
          <div class="stat"><div class="label">Growth hooks</div><div class="value">{growth}</div></div>
          <div class="stat"><div class="label">Cross-brand</div><div class="value">{cross}</div></div>
          <div class="stat"><div class="label">Pending review</div><div class="value">{pending}</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_overview, tab_themes, tab_hitl, tab_feed, tab_arch = st.tabs(
        ["Overview", "Themes", "Alerts", "Feed", "Architecture"]
    )

    with tab_overview:
        left, right = st.columns(2, gap="large")
        with left:
            st.markdown('<div class="section-label">By category</div>', unsafe_allow_html=True)
            if len(df):
                cat_counts = (
                    df["category_label"]
                    .value_counts()
                    .rename_axis("category")
                    .reset_index(name="count")
                    .sort_values("count", ascending=True)
                )
                fig = px.bar(
                    cat_counts,
                    x="count",
                    y="category",
                    orientation="h",
                    color_discrete_sequence=["#1B4D6E"],
                )
                fig.update_traces(hovertemplate="%{y}: %{x}<extra></extra>")
                st.plotly_chart(
                    chart_layout(fig, height=360, horizontal=True),
                    use_container_width=True,
                    config={"displayModeBar": False},
                )
        with right:
            st.markdown('<div class="section-label">Severity by brand</div>', unsafe_allow_html=True)
            if len(df):
                brand_sev = (
                    df.groupby(["brand", "severity"]).size().reset_index(name="count")
                )
                fig2 = px.bar(
                    brand_sev,
                    x="brand",
                    y="count",
                    color="severity",
                    color_discrete_map=SEVERITY_COLOR,
                )
                fig2.update_traces(
                    hovertemplate="%{x} | %{legendgroup}: %{y}<extra></extra>"
                )
                st.plotly_chart(
                    chart_layout(fig2),
                    use_container_width=True,
                    config={"displayModeBar": False},
                )

        st.markdown('<div class="section-label">Signals</div>', unsafe_allow_html=True)
        snap = (
            df[["brand", "sku", "channel", "severity", "category_label", "summary"]]
            .rename(columns={"category_label": "category"})
            .sort_values(["severity", "brand"])
        )
        st.dataframe(
            snap,
            use_container_width=True,
            hide_index=True,
            height=420,
        )

    with tab_themes:
        st.markdown(
            '<p class="intro">Patterns that show up in two or more brands. Useful for shared packaging, QC, logistics, and product roadmap decisions.</p>',
            unsafe_allow_html=True,
        )
        visible = [
            t
            for t in themes
            if any(b in brand_filter for b in t.brands_affected)
        ]
        visible = sorted(visible, key=lambda t: (not t.cross_brand, -t.count))

        for theme in visible:
            cross_tag = (
                '<span class="tag-cross">Cross-brand</span>' if theme.cross_brand else ""
            )
            with st.expander(
                f"{theme.label}  |  {theme.count} signals  |  {theme.severity_peak.value}",
                expanded=theme.cross_brand
                and theme.severity_peak.value in {"critical", "high"},
            ):
                st.markdown(
                    f"{sev_badge(theme.severity_peak.value)}{cross_tag}",
                    unsafe_allow_html=True,
                )
                st.write(theme.insight)
                st.caption(
                    f"{', '.join(theme.brands_affected)}  |  sentiment {theme.avg_sentiment:+.2f}"
                )
                subset = df[df["id"].isin(theme.feedback_ids)]
                if len(subset):
                    st.dataframe(
                        subset[["brand", "sku", "severity", "summary"]],
                        use_container_width=True,
                        hide_index=True,
                        height=min(360, 48 + len(subset) * 38),
                    )

    with tab_hitl:
        st.markdown(
            '<p class="intro">Agents draft alerts. Brand teams are notified only after a human approves.</p>',
            unsafe_allow_html=True,
        )
        status_filter = st.radio(
            "Queue",
            options=["pending", "approved", "dismissed", "all"],
            horizontal=True,
            label_visibility="collapsed",
        )

        working = list(alerts)
        changed = False
        shown = 0

        for i, alert in enumerate(working):
            if status_filter != "all" and alert.status.value != status_filter:
                continue
            if not any(b in brand_filter for b in alert.brands):
                continue
            shown += 1

            st.markdown(
                f"""
                <div class="row">
                  <div class="row-meta">{sev_badge(alert.severity.value)}{', '.join(alert.brands)} | {alert.status.value}</div>
                  <div class="row-title">{alert.title}</div>
                  <div class="row-body">{alert.reason}</div>
                  <div class="row-meta">Owners: {', '.join(alert.recommended_owners)} | {len(alert.feedback_ids)} feedback</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if alert.status == AlertStatus.PENDING:
                a1, a2, _ = st.columns([1, 1, 6])
                if a1.button("Approve", key=f"ok-{alert.alert_id}", type="primary"):
                    working[i] = alert.model_copy(
                        update={"status": AlertStatus.APPROVED}
                    )
                    changed = True
                if a2.button("Dismiss", key=f"no-{alert.alert_id}"):
                    working[i] = alert.model_copy(
                        update={"status": AlertStatus.DISMISSED}
                    )
                    changed = True

        if shown == 0:
            st.caption("No alerts in this queue.")

        if changed:
            save_alerts(working)
            st.session_state.alerts_override = working
            st.rerun()

        st.caption(
            f"Updated {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}"
        )

    with tab_feed:
        q = st.text_input(
            "Search", placeholder="Search feedback...", label_visibility="collapsed"
        )
        view = df.copy()
        if q:
            view = view[view["text"].str.contains(q, case=False, na=False)]

        if len(view) == 0:
            st.caption("No matching feedback.")
        else:
            for _, row in view.sort_values("created_at", ascending=False).iterrows():
                st.markdown(
                    f"""
                    <div class="row">
                      <div class="row-meta">{sev_badge(row['severity'])}{row['brand']} | {row['sku']} | {row['channel']} | {row['category_label']}</div>
                      <div class="row-body">{row['text']}</div>
                      <div class="row-meta">{row['action']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    with tab_arch:
        st.markdown(
            """
            <p class="intro">One central pipeline for many brands. Humans stay on the release decision.</p>
            """,
            unsafe_allow_html=True,
        )
        c1, c2 = st.columns(2, gap="large")
        with c1:
            st.markdown("##### Flow")
            st.code(
                "Sources\n"
                "  -> Ingest\n"
                "  -> Classify\n"
                "  -> Cluster\n"
                "  -> Alert (draft)\n"
                "  -> HITL approve\n"
                "  -> Brand / product teams",
                language=None,
            )
        with c2:
            st.markdown("##### Why central")
            st.markdown(
                "- Shared failures only show up when you aggregate\n"
                "- One QC or packaging fix helps multiple brands\n"
                "- Growth hooks feed a portfolio roadmap"
            )

        st.markdown("##### POC to 30-day MVP")
        st.dataframe(
            pd.DataFrame(
                [
                    ["Ingest", "JSON seed", "Marketplace + helpdesk + social"],
                    ["Classify", "Heuristic (+ OpenAI)", "Fine-tuned + eval set"],
                    ["Store", "Local JSON", "Postgres + pgvector"],
                    ["Orchestration", "Python pipeline", "LangGraph / Temporal"],
                    ["UI", "This Streamlit app", "Internal app + Slack"],
                    ["HITL", "Approve / dismiss", "Owner routing rules"],
                ],
                columns=["Layer", "POC", "MVP"],
            ),
            use_container_width=True,
            hide_index=True,
        )


if __name__ == "__main__":
    main()
