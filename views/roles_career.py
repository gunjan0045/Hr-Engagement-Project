import streamlit as st
from src import charts, ui
from src.context import get_context, chart


def render():
    ctx = get_context()

    ui.section_header("Role & Career Stage", "Compare engagement across roles, seniority, tenure, and promotion history.")
    chart("Engagement by job role", charts.role_engagement, "Roles sorted by average engagement; the dashed line marks the filtered selection average.", "role-chart")
    left, right = st.columns(2)
    chart("Engagement by job level", charts.job_level_engagement, "Average engagement at each job level; hover for headcounts.", "level-chart", left)
    chart("Engagement across company tenure", charts.tenure_engagement, "Cohort averages and a three-group moving average. These are cross-sectional cohorts, not a time series.", "tenure-chart", right)
    chart("Promotion history & engagement", charts.promotion_scatter, "Bubble area represents employees with identical scores, promotion history, and risk. Small horizontal offsets separate risk groups.", "promotion-chart")
    left, right = st.columns(2)
    chart("Time in current role", charts.current_role_engagement, "Observed averages and descriptive smoothing across years in the current role.", "current-role-chart", left)
    chart("Promotion recency", charts.stagnation_engagement, "Average engagement: promoted within three years versus three or more years ago.", "stagnation-chart", right)


if __name__ == "__main__":
    render()
