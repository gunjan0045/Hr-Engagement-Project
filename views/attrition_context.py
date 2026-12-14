import streamlit as st
from src import charts, ui
from src.context import get_context, chart


def render():
    ctx = get_context()
    f = ctx.f
    ui.section_header("Engagement vs Attrition", "Compare employees who stayed and left to add context to engagement and workload signals.")
    ui.insight_card("Attrition is context only. These comparisons do not predict who will leave or establish why anyone left.")
    left, right = st.columns(2)
    chart("Engagement: stayed vs left", charts.attrition_engagement, "Boxes show median and interquartile range; points show individual employee scores.", "attrition-box", left)
    chart("Burnout: stayed vs left", charts.attrition_burnout, "Average burnout score for each employee status, on the same 0–2 scale.", "attrition-risk", right)
    st.dataframe(f.assign(Status=f.Attrition.map({0: "Stayed", 1: "Left"})).groupby("Status").agg(Employees=("EngagementIndex", "size"), Engagement=("EngagementIndex", "mean"), WorkLifeBalance=("WorkLifeBalance", "mean"), WorkloadStress=("WorkloadStress", "mean")).round(2), width="stretch")


if __name__ == "__main__":
    render()
