"""FP&A Automation Engine — Streamlit application.

Upload actuals/budget CSVs (or load sample data) to generate a full P&L
variance analysis, KPI summary, charts, top-driver breakdown, and
AI-generated management commentary.
"""

import os

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from variance_engine import (
    METRIC_COLUMNS,
    FAVORABLE_WHEN_ABOVE,
    calculate_summary_metrics,
    calculate_variance,
    get_top_drivers,
)

# ---------------------------------------------------------------------------
# Color scheme
# ---------------------------------------------------------------------------
COLOR_HEADER_DARK = "#1F4E79"
COLOR_HEADER_LIGHT = "#2E75B6"
COLOR_FAVORABLE = "#2E7D32"
COLOR_UNFAVORABLE = "#C62828"
COLOR_GRAY = "#B0B0B0"

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="FP&A Automation Engine",
    layout="wide",
    page_icon="📊",
)

# ---------------------------------------------------------------------------
# Section 1: Header
# ---------------------------------------------------------------------------
st.markdown(
    f"<h1 style='color:{COLOR_HEADER_DARK}; margin-bottom:0;'>FP&A Automation Engine</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p style='color:gray; font-size:1.05rem;'>Upload actuals and budget CSVs to "
    "generate a full variance analysis and AI-powered management commentary</p>",
    unsafe_allow_html=True,
)
st.divider()

# ---------------------------------------------------------------------------
# Section 2: File upload
# ---------------------------------------------------------------------------
upload_col1, upload_col2 = st.columns(2)

with upload_col1:
    actuals_upload = st.file_uploader("Upload Actuals CSV", type=["csv"], key="actuals_upload")

with upload_col2:
    budget_upload = st.file_uploader("Upload Budget CSV", type=["csv"], key="budget_upload")

# Centered "Load Sample Data" button
_, center_col, _ = st.columns([1, 1, 1])
with center_col:
    load_sample_clicked = st.button("Load Sample Data", use_container_width=True)

# Resolve sample data path relative to this file so it works from any cwd
APP_DIR = os.path.dirname(os.path.abspath(__file__))
SAMPLE_ACTUALS_PATH = os.path.join(APP_DIR, "sample_data", "actuals.csv")
SAMPLE_BUDGET_PATH = os.path.join(APP_DIR, "sample_data", "budget.csv")

if load_sample_clicked:
    st.session_state["actuals_df"] = pd.read_csv(SAMPLE_ACTUALS_PATH)
    st.session_state["budget_df"] = pd.read_csv(SAMPLE_BUDGET_PATH)

if actuals_upload is not None and budget_upload is not None:
    st.session_state["actuals_df"] = pd.read_csv(actuals_upload)
    st.session_state["budget_df"] = pd.read_csv(budget_upload)

data_loaded = "actuals_df" in st.session_state and "budget_df" in st.session_state

if not data_loaded:
    st.info("Upload both CSVs, or click **Load Sample Data**, to run the variance analysis.")
    st.stop()

actuals_df = st.session_state["actuals_df"]
budget_df = st.session_state["budget_df"]

# ---------------------------------------------------------------------------
# Section 3: Data preview
# ---------------------------------------------------------------------------
preview_col1, preview_col2 = st.columns(2)
with preview_col1:
    with st.expander("Preview Actuals"):
        st.dataframe(actuals_df, use_container_width=True)
with preview_col2:
    with st.expander("Preview Budget"):
        st.dataframe(budget_df, use_container_width=True)

# Run the core variance calculations once data is available
variance_df = calculate_variance(actuals_df, budget_df)
summary_metrics = calculate_summary_metrics(actuals_df, budget_df, variance_df)
top_drivers = get_top_drivers(variance_df)

# ---------------------------------------------------------------------------
# Section 4: KPI strip
# ---------------------------------------------------------------------------
st.markdown(
    f"<h3 style='color:{COLOR_HEADER_DARK};'>Key Metrics</h3>", unsafe_allow_html=True
)
kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)

with kpi_col1:
    ebitda_var = summary_metrics["avg_monthly_ebitda_variance"]
    st.metric(
        "Avg Monthly EBITDA Variance",
        f"${ebitda_var:,.0f}",
        delta=f"{'Favorable' if ebitda_var >= 0 else 'Unfavorable'}",
        delta_color="normal" if ebitda_var >= 0 else "inverse",
    )

with kpi_col2:
    rev_var = summary_metrics["total_revenue_variance"]
    st.metric(
        "Total Revenue Variance",
        f"${rev_var:,.0f}",
        delta=f"{'Favorable' if rev_var >= 0 else 'Unfavorable'}",
        delta_color="normal" if rev_var >= 0 else "inverse",
    )

with kpi_col3:
    opex_var = summary_metrics["total_opex_variance"]
    # For OpEx, lower actual than budget (negative variance) is favorable
    st.metric(
        "Total OpEx Variance",
        f"${opex_var:,.0f}",
        delta=f"{'Favorable' if opex_var <= 0 else 'Unfavorable'}",
        delta_color="inverse" if opex_var <= 0 else "normal",
    )

with kpi_col4:
    margin_actual = summary_metrics["avg_gross_margin_actual"]
    margin_budget = summary_metrics["avg_gross_margin_budget"]
    st.metric(
        "Gross Margin (Actual vs Budget)",
        f"{margin_actual:.1f}%",
        delta=f"{margin_actual - margin_budget:+.1f} pts vs budget",
    )

# ---------------------------------------------------------------------------
# Section 5: Full variance analysis table
# ---------------------------------------------------------------------------
st.markdown(
    f"<h3 style='color:{COLOR_HEADER_DARK};'>Full Variance Analysis</h3>",
    unsafe_allow_html=True,
)


def _style_variance_table(df: pd.DataFrame):
    """Color Dollar_Variance green when favorable, red when unfavorable."""

    def _color_row(row):
        color = COLOR_FAVORABLE if row["Favorable"] else COLOR_UNFAVORABLE
        return [
            f"color: {color}; font-weight: 600;" if col == "Dollar_Variance" else ""
            for col in df.columns
        ]

    return df.style.apply(_color_row, axis=1).format(
        {"Actual": "${:,.0f}", "Budget": "${:,.0f}", "Dollar_Variance": "${:,.0f}", "Percent_Variance": "{:+.1f}%"}
    )


st.dataframe(_style_variance_table(variance_df), use_container_width=True, height=350)

# ---------------------------------------------------------------------------
# Section 6: Charts
# ---------------------------------------------------------------------------
st.markdown(f"<h3 style='color:{COLOR_HEADER_DARK};'>Charts</h3>", unsafe_allow_html=True)
chart_col1, chart_col2, chart_col3 = st.columns(3)

with chart_col1:
    fig_revenue = go.Figure(
        data=[
            go.Bar(name="Actual", x=actuals_df["Month"], y=actuals_df["Revenue"], marker_color=COLOR_HEADER_LIGHT),
            go.Bar(name="Budget", x=budget_df["Month"], y=budget_df["Revenue"], marker_color=COLOR_GRAY),
        ]
    )
    fig_revenue.update_layout(
        title="Actual vs Budget Revenue by Month", barmode="group", height=350
    )
    st.plotly_chart(fig_revenue, use_container_width=True)

with chart_col2:
    fig_ebitda = go.Figure(
        data=[
            go.Bar(name="Actual", x=actuals_df["Month"], y=actuals_df["EBITDA"], marker_color=COLOR_FAVORABLE),
            go.Bar(name="Budget", x=budget_df["Month"], y=budget_df["EBITDA"], marker_color=COLOR_GRAY),
        ]
    )
    fig_ebitda.update_layout(
        title="Actual vs Budget EBITDA by Month", barmode="group", height=350
    )
    st.plotly_chart(fig_ebitda, use_container_width=True)

with chart_col3:
    avg_variance_by_metric = variance_df.groupby("Metric")["Dollar_Variance"].mean().reindex(METRIC_COLUMNS)

    def _metric_is_favorable(metric, avg_value):
        if metric in FAVORABLE_WHEN_ABOVE:
            return avg_value >= 0
        return avg_value <= 0

    bar_colors = [
        COLOR_FAVORABLE if _metric_is_favorable(metric, val) else COLOR_UNFAVORABLE
        for metric, val in avg_variance_by_metric.items()
    ]

    fig_metric = go.Figure(
        data=[
            go.Bar(
                x=avg_variance_by_metric.index,
                y=avg_variance_by_metric.values,
                marker_color=bar_colors,
            )
        ]
    )
    fig_metric.update_layout(
        title="Average Dollar Variance by P&L Metric", height=350
    )
    st.plotly_chart(fig_metric, use_container_width=True)

# ---------------------------------------------------------------------------
# Section 7: Top variance drivers
# ---------------------------------------------------------------------------
st.markdown(f"<h3 style='color:{COLOR_HEADER_DARK};'>Top Variance Drivers</h3>", unsafe_allow_html=True)
driver_cols = st.columns(3)

for col, (_, driver) in zip(driver_cols, top_drivers.iterrows()):
    with col:
        st.markdown(f"**{driver['Metric']}** ({driver['Month']})")
        st.markdown(f"### ${driver['Dollar_Variance']:,.0f}")
        if driver["Favorable"]:
            st.success("Favorable")
        else:
            st.error("Unfavorable")

# ---------------------------------------------------------------------------
# Section 9: Export
# ---------------------------------------------------------------------------
st.markdown(f"<h3 style='color:{COLOR_HEADER_DARK};'>Export</h3>", unsafe_allow_html=True)
export_col1, export_col2 = st.columns(2)

with export_col1:
    st.download_button(
        "Download Full Variance CSV",
        data=variance_df.to_csv(index=False).encode("utf-8"),
        file_name="variance_analysis.csv",
        mime="text/csv",
        use_container_width=True,
    )

with export_col2:
    summary_df = pd.DataFrame([summary_metrics])
    st.download_button(
        "Download Summary Metrics CSV",
        data=summary_df.to_csv(index=False).encode("utf-8"),
        file_name="summary_metrics.csv",
        mime="text/csv",
        use_container_width=True,
    )
