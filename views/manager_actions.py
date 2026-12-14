import streamlit as st
from src import ui
from src.context import get_context, actions_card


def render():
    ctx = get_context()
    f = ctx.f
    threshold = ctx.threshold
    low = ctx.low
    high = ctx.high
    priority_department = ctx.priority_department
    ui.section_header("Manager Action Panel", "Turn workforce signals into focused listening, workload reviews, and manager check-ins.")
    with st.container(key="action-row"):
        for column, label, value, note in zip(st.columns(3), ["Low-engagement employees", "High-burnout employees", "Top priority department"], [f"{len(low):,}", f"{len(high):,}", priority_department], [f"Engagement below {threshold}", "Overtime + low balance", "Highest risk share; lowest engagement if no High risk"]):
            with column:
                ui.kpi_card(label, value, note, "warning" if label != "Top priority department" else "neutral")
    actions_card()
    ui.section_header("Low-engagement alerts", f"Employees scoring strictly below {threshold}/100. Download the complete selection for follow-up.")
    show = ["Department", "JobRole", "JobLevel", "YearsAtCompany", "OverTime", "WorkLifeBalance", "EngagementIndex", "BurnoutRisk"]
    alerts = low[show].sort_values("EngagementIndex").round(1)
    if low.empty:
        st.success("No employees are below the current engagement threshold.")
    else:
        risk_text = {"Low": "color: #15803D", "Medium": "color: #B45309", "High": "color: #DC2626; font-weight: 600"}
        st.dataframe(alerts.style.map(lambda value: risk_text.get(value, ""), subset=["BurnoutRisk"]), hide_index=True, width="stretch", column_order=["Department", "JobRole", "EngagementIndex", "BurnoutRisk", "OverTime", "JobLevel", "YearsAtCompany", "WorkLifeBalance"], column_config={
            "Department": st.column_config.TextColumn("Department", width=205),
            "JobRole": st.column_config.TextColumn("Job role", width=225),
            "EngagementIndex": st.column_config.ProgressColumn("Engagement", width=125, min_value=0, max_value=100, format="%.1f"),
            "BurnoutRisk": st.column_config.TextColumn("Burnout risk", width=110),
            "OverTime": st.column_config.TextColumn("Overtime", width=90),
            "JobLevel": st.column_config.NumberColumn("Level", width=65, format="%d"),
            "YearsAtCompany": st.column_config.NumberColumn("Tenure (y)", width=90, format="%d"),
            "WorkLifeBalance": st.column_config.NumberColumn("WLB / 4", width=85, format="%.1f"),
        })
        st.download_button("Download alerts (CSV)", alerts.to_csv(index=False).encode("utf-8"), "low_engagement_alerts.csv", mime="text/csv")
    ui.section_header("Priority intervention areas", "Combines low-engagement and High-burnout flags; an employee can contribute both flags.")
    priority = f.assign(LowEng=f.EngagementIndex.lt(threshold), HighBurn=f.BurnoutRisk.eq("High")).groupby(["Department", "JobRole"]).agg(Employees=("EngagementIndex", "size"), AvgEngagement=("EngagementIndex", "mean"), LowEngaged=("LowEng", "sum"), HighBurnout=("HighBurn", "sum")).reset_index()
    priority["PriorityScore"] = (priority.LowEngaged + priority.HighBurnout) / priority.Employees * 100
    st.dataframe(priority.sort_values("PriorityScore", ascending=False).round(1), hide_index=True, width="stretch", column_order=["Department", "JobRole", "PriorityScore", "AvgEngagement", "Employees", "LowEngaged", "HighBurnout"], column_config={
        "Department": st.column_config.TextColumn("Department", width=205),
        "JobRole": st.column_config.TextColumn("Job role", width=225),
        "PriorityScore": st.column_config.ProgressColumn("Priority / 200", width=145, min_value=0, max_value=200, format="%.1f"),
        "AvgEngagement": st.column_config.ProgressColumn("Engagement", width=125, min_value=0, max_value=100, format="%.1f"),
        "Employees": st.column_config.NumberColumn("Employees", width=100),
        "LowEngaged": st.column_config.NumberColumn("Low count", width=100),
        "HighBurnout": st.column_config.NumberColumn("High count", width=100),
    })


if __name__ == "__main__":
    render()
