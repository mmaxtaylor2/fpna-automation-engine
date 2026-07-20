"""Core variance analysis logic for the FP&A Automation Engine.

Works with actuals/budget DataFrames shaped like the sample CSVs:
Month, Revenue, COGS, Gross_Profit, SalesMarketing, RD, GA, Total_OpEx, EBITDA
"""

import pandas as pd

# P&L metrics compared between actuals and budget
METRIC_COLUMNS = [
    "Revenue",
    "COGS",
    "Gross_Profit",
    "SalesMarketing",
    "RD",
    "GA",
    "Total_OpEx",
    "EBITDA",
]

# Metrics where a HIGHER actual than budget is favorable (revenue-like)
FAVORABLE_WHEN_ABOVE = {"Revenue", "Gross_Profit", "EBITDA"}

# Metrics where a LOWER actual than budget is favorable (cost-like)
FAVORABLE_WHEN_BELOW = {"COGS", "SalesMarketing", "RD", "GA", "Total_OpEx"}


def calculate_variance(actuals_df: pd.DataFrame, budget_df: pd.DataFrame) -> pd.DataFrame:
    """Merge actuals and budget on Month and compute variance for every metric.

    Returns a long-format DataFrame with one row per Month x Metric:
    Month, Metric, Actual, Budget, Dollar_Variance, Percent_Variance, Favorable
    """
    actuals_long = actuals_df.melt(
        id_vars="Month", value_vars=METRIC_COLUMNS, var_name="Metric", value_name="Actual"
    )
    budget_long = budget_df.melt(
        id_vars="Month", value_vars=METRIC_COLUMNS, var_name="Metric", value_name="Budget"
    )

    variance_df = actuals_long.merge(budget_long, on=["Month", "Metric"])

    variance_df["Dollar_Variance"] = variance_df["Actual"] - variance_df["Budget"]
    variance_df["Percent_Variance"] = (
        variance_df["Dollar_Variance"] / variance_df["Budget"]
    ) * 100

    def is_favorable(row):
        if row["Metric"] in FAVORABLE_WHEN_ABOVE:
            return row["Actual"] > row["Budget"]
        return row["Actual"] < row["Budget"]

    variance_df["Favorable"] = variance_df.apply(is_favorable, axis=1)

    return variance_df


def get_top_drivers(variance_df: pd.DataFrame) -> pd.DataFrame:
    """Return the 3 rows with the largest absolute Dollar_Variance."""
    ranked = variance_df.assign(Abs_Variance=variance_df["Dollar_Variance"].abs())
    top3 = ranked.sort_values("Abs_Variance", ascending=False).head(3)
    return top3[["Month", "Metric", "Dollar_Variance", "Percent_Variance", "Favorable"]].reset_index(
        drop=True
    )


def calculate_summary_metrics(
    actuals_df: pd.DataFrame, budget_df: pd.DataFrame, variance_df: pd.DataFrame
) -> dict:
    """Compute headline KPI summary metrics for the dashboard."""
    ebitda_variance = variance_df.loc[variance_df["Metric"] == "EBITDA", "Dollar_Variance"]
    revenue_variance = variance_df.loc[variance_df["Metric"] == "Revenue", "Dollar_Variance"]
    opex_variance = variance_df.loc[variance_df["Metric"] == "Total_OpEx", "Dollar_Variance"]

    avg_gross_margin_actual = (actuals_df["Gross_Profit"] / actuals_df["Revenue"] * 100).mean()
    avg_gross_margin_budget = (budget_df["Gross_Profit"] / budget_df["Revenue"] * 100).mean()

    return {
        "avg_monthly_ebitda_variance": ebitda_variance.mean(),
        "total_revenue_variance": revenue_variance.sum(),
        "total_opex_variance": opex_variance.sum(),
        "avg_gross_margin_actual": avg_gross_margin_actual,
        "avg_gross_margin_budget": avg_gross_margin_budget,
    }
