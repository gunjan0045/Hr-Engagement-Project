import streamlit as st
from src import charts, ui
from src.context import get_context, chart


def render():
    ctx = get_context()
    f = ctx.f
    low = ctx.low
    high = ctx.high
    ui.section_header("Burnout Risk", "Explore workload signals and locate groups reporting both overtime and low work-life balance.")
    left, right = st.columns(2)
    chart("Burnout risk composition", charts.burnout_donut, "Employee shares in Low, Medium, and High risk; the center highlights High risk.", "risk-donut", left)
    chart("Burnout by department", charts.department_burnout, "Average descriptive burnout score on a 0–2 scale by department.", "department-risk", right)
    left, right = st.columns(2)
    chart("Work-life balance × overtime", charts.burnout_heatmap, "Employee counts at each work-life balance rating and overtime status.", "risk-heatmap", left)
    chart("Where high burnout is concentrated", charts.burnout_treemap, "High-risk headcounts by department and job role; hover small segments for full labels.", "risk-treemap", right)
    ui.section_header("High-risk employee segments", "Ranked by High-risk headcount. The bar shows the share of each segment at High risk.")
    segments = f.assign(HighRisk=f.BurnoutRisk.eq("High")).groupby(["Department", "JobRole"]).agg(Employees=("HighRisk", "size"), HighRiskEmployees=("HighRisk", "sum")).reset_index()
    segments["HighRiskShare"] = segments.HighRiskEmployees / segments.Employees * 100
    st.dataframe(segments[segments.HighRiskEmployees.gt(0)].sort_values("HighRiskEmployees", ascending=False), hide_index=True, width="stretch", column_config={"JobRole": st.column_config.TextColumn("Job role", width="large"), "HighRiskEmployees": "High risk employees", "HighRiskShare": st.column_config.ProgressColumn("High risk share (%)", min_value=0, max_value=100, format="%.1f%%")})
    if high.empty:
        ui.insight_card("No High-burnout employees in this selection.", "success")


if __name__ == "__main__":
    render()
