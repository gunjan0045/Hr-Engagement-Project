import streamlit as st
from src import ui
from src.context import get_context, actions_card


def render():
    ctx = get_context()
    f = ctx.f
    df = ctx.df
    threshold = ctx.threshold
    low = ctx.low
    high = ctx.high
    department_engagement = ctx.department_engagement
    gap_text = ctx.gap_text
    ui.section_header("Executive Summary", "Your workforce at a glance. A focused overview of engagement, risk, and where to act first.")
    headlines = [("Employees in view", f"{len(f):,}", f"{len(f) / len(df):.1%} of workforce"), ("Low engagement", f"{len(low):,}", f"Scores below {threshold}/100"), ("High burnout risk", f"{len(high):,}", f"{len(high) / len(f):.1%} of selection"), ("Overtime share", f"{f.OverTimeFlag.mean():.1%}", "Reported overtime")]
    with st.container(key="headline-row"):
        for column, (label, value, subtitle) in zip(st.columns(4), headlines):
            with column:
                ui.kpi_card(label, value, subtitle, "neutral")
    left, right = st.columns(2)
    with left:
        with ui.chart_card("Signals to watch", "Three observations from the filtered workforce"):
            ui.insight_card(f"Lowest department engagement: {department_engagement.idxmin()} at {department_engagement.min():.1f}/100.")
            ui.insight_card(f"{len(high):,} employees ({len(high) / len(f):.1%}) have both overtime and a work-life balance rating of 1 or 2.", "alert" if len(high) else "success")
            ui.insight_card(gap_text)
    with right:
        actions_card()
    st.caption("These descriptive signals help prioritize conversations. The sample data is one snapshot; changes over time are not inferred.")


if __name__ == "__main__":
    render()
