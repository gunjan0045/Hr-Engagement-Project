import streamlit as st
from src import charts, ui
from src.context import get_context, chart
from src.metrics import SAT_COLS


def render():
    ctx = get_context()
    threshold = ctx.threshold
    ui.section_header("Engagement Health", "Understand the overall score, the spread of experiences, and the four ratings behind engagement.")
    left, right = st.columns([1, 1.4])
    chart("Organization engagement score", lambda rows: charts.gauge(rows, threshold), "Average engagement; the red marker is your alert cut-off.", "gauge", left)
    chart("Engagement distribution", lambda rows: charts.engagement_distribution(rows, threshold), "Employee counts by score; the curve is descriptive smoothing and the shaded zone is below the cut-off.", "distribution", right)
    titles = ["Job involvement", "Job satisfaction", "Environment satisfaction", "Relationship satisfaction"]
    for start in (0, 2):
        for column, name, title in zip(st.columns(2), SAT_COLS[start:start + 2], titles[start:start + 2]):
            chart(title, lambda rows, c=name: charts.satisfaction_distribution(rows, c), "Employees at each rating, from 1 (lowest) to 4 (highest).", name, column)
    chart("Department rating profiles", charts.department_radar, "Average original ratings across the four engagement dimensions, grouped by department.", "radar")


if __name__ == "__main__":
    render()
