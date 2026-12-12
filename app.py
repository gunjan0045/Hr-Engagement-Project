from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from src.metrics import build_metrics

st.set_page_config(
    page_title="Employee Engagement & Burnout Diagnostics",
    page_icon="??",
    layout="wide",
)

DATA_FILE = Path(__file__).parent / "data" / "employee_data.csv"
SAT_COLS = ["JobInvolvement", "JobSatisfaction", "EnvironmentSatisfaction", "RelationshipSatisfaction"]


# ----------------------------------------------------------------------------
# 1. DATA LOADING + FEATURE ENGINEERING
# ----------------------------------------------------------------------------
# Cache the shared metric calculation.
cached_build_metrics = st.cache_data(build_metrics)

@st.cache_data
def load_file(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


if DATA_FILE.exists():
    raw = load_file(DATA_FILE)
else:
    st.warning("Dataset nahi mila. CSV upload karein (ya `data/employee_data.csv` me rakhein).")
    up = st.file_uploader("Upload employee CSV", type="csv")
    if up is None:
        st.stop()
    raw = pd.read_csv(up)

df = cached_build_metrics(raw)

# ----------------------------------------------------------------------------
# 2. SIDEBAR FILTERS (User Capabilities)
# ----------------------------------------------------------------------------
st.sidebar.header("Filters")
depts = st.sidebar.multiselect("Department", sorted(df["Department"].unique()), default=sorted(df["Department"].unique()))
roles_avail = sorted(df[df["Department"].isin(depts)]["JobRole"].unique())
roles = st.sidebar.multiselect("Job Role", roles_avail, default=roles_avail)
ot = st.sidebar.radio("Overtime", ["All", "Only Overtime", "No Overtime"], horizontal=True)
threshold = st.sidebar.slider("Engagement threshold (low-engagement cut-off)", 0, 100, 50)
ten_min, ten_max = int(df["YearsAtCompany"].min()), int(df["YearsAtCompany"].max())
tenure = st.sidebar.slider("Tenure range (years at company)", ten_min, ten_max, (ten_min, ten_max))

f = df[df["Department"].isin(depts) & df["JobRole"].isin(roles)]
if ot == "Only Overtime":
    f = f[f["OverTimeFlag"] == 1]
elif ot == "No Overtime":
    f = f[f["OverTimeFlag"] == 0]
f = f[f["YearsAtCompany"].between(*tenure)]

st.title("Employee Engagement, Satisfaction & Burnout Diagnostics")
st.caption("Early-warning analytics for HR: detect disengagement and burnout *before* attrition happens.")

if f.empty:
    st.error("Selected filters me koi employee nahi mila. Filters change karein.")
    st.stop()

# ----------------------------------------------------------------------------
# 3. KPI ROW
# ----------------------------------------------------------------------------
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Engagement Index", f"{f['EngagementIndex'].mean():.1f} / 100", help='Mean of ((rating - 1) / 3) across the four engagement dimensions, times 100.')
k2.metric("Burnout Risk Score", f"{f['BurnoutScore'].mean():.2f} / 2", help='Mean of OverTimeFlag + (WorkLifeBalance <= 2), on a 0?2 scale.')
k3.metric("Work-Life Balance Index", f"{f['WorkLifeBalance'].mean():.2f} / 4", help='Mean validated WorkLifeBalance rating on the 1?4 scale.')
k4.metric("Satisfaction Stability", f"{f['SatisfactionStability'].mean():.1f}", help='Mean of (1 - population std of four normalized ratings / 0.5) ? 100.')
k5.metric("Workload Stress", f"{f['WorkloadStress'].mean():.1f}", help='Mean of ((TravelScore / 2) + OverTimeFlag) / 2 ? 100.')
st.caption(f"Employees in view: **{len(f):,}** of {len(df):,}")

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    ["Engagement Health", "Burnout Risk", "Role & Career Stage", "Manager Action Panel", "Engagement vs Attrition", "Methodology"]
)

# ---------------- Tab 1: Engagement Health Overview ----------------
with tab1:
    department_engagement = f.groupby("Department")["EngagementIndex"].mean()
    overtime_engagement = f.groupby("OverTimeFlag")["EngagementIndex"].mean()
    gap_text = (f"Overtime minus non-overtime engagement: {overtime_engagement[1] - overtime_engagement[0]:+.2f} points."
                if {0, 1}.issubset(overtime_engagement.index) else "Overtime engagement gap unavailable: both groups must be in the filtered data.")
    st.info("Auto insights\n\n"
            f"- Lowest average engagement: {department_engagement.idxmin()} ({department_engagement.min():.2f}/100).\n"
            f"- High burnout risk: {f['BurnoutRisk'].eq('High').mean():.2%} of employees.\n"
            f"- {gap_text}")
    c1, c2 = st.columns([1, 2])
    with c1:
        fig = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=f["EngagementIndex"].mean(),
                title={"text": "Organization Engagement Score"},
                gauge={
                    "axis": {"range": [0, 100]},
                    "steps": [
                        {"range": [0, 40], "color": "#f8d7da"},
                        {"range": [40, 70], "color": "#fff3cd"},
                        {"range": [70, 100], "color": "#d4edda"},
                    ],
                },
            )
        )
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.histogram(f, x="EngagementIndex", nbins=25, title="Engagement Index Distribution")
        fig.add_vline(x=threshold, line_dash="dash", line_color="red", annotation_text="Threshold")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Satisfaction distribution")
    cols = st.columns(4)
    for col, name in zip(cols, SAT_COLS):
        counts = f[name].round().astype(int).value_counts().sort_index().reset_index()
        counts.columns = [name, "Employees"]
        col.plotly_chart(
            px.bar(counts, x=name, y="Employees", title=name), use_container_width=True
        )

# ---------------- Tab 2: Burnout Risk Dashboard ----------------
with tab2:
    c1, c2 = st.columns(2)
    risk_order = ["Low", "Medium", "High"]
    rc = f["BurnoutRisk"].value_counts().reindex(risk_order).fillna(0).reset_index()
    rc.columns = ["BurnoutRisk", "Employees"]
    c1.plotly_chart(
        px.pie(rc, names="BurnoutRisk", values="Employees", title="Burnout Risk Levels",
               color="BurnoutRisk", color_discrete_map={"Low": "#2ecc71", "Medium": "#f1c40f", "High": "#e74c3c"}),
        use_container_width=True,
    )
    dep = f.groupby("Department")["BurnoutScore"].mean().reset_index()
    c2.plotly_chart(px.bar(dep, x="Department", y="BurnoutScore", title="Avg Burnout Score by Department"),
                    use_container_width=True)

    st.subheader("Overtime & work-life imbalance")
    heat = pd.crosstab(f["WorkLifeBalance"].round().astype(int), f["OverTime"])
    st.plotly_chart(px.imshow(heat, text_auto=True, aspect="auto", title="WorkLifeBalance vs OverTime (headcount)"),
                    use_container_width=True)

    st.subheader("Workload & stress analysis")
    a, b, c = st.columns(3)
    a.plotly_chart(px.bar(f.groupby("OverTime")["EngagementIndex"].mean().reset_index(),
                          x="OverTime", y="EngagementIndex", title="Engagement: Overtime vs Not"),
                   use_container_width=True)
    b.plotly_chart(px.bar(f.groupby("BusinessTravel")["EngagementIndex"].mean().reset_index(),
                          x="BusinessTravel", y="EngagementIndex", title="Engagement by Travel Frequency"),
                   use_container_width=True)
    c.plotly_chart(px.bar(f.groupby("CommuteBand", observed=True)["EngagementIndex"].mean().reset_index(),
                          x="CommuteBand", y="EngagementIndex", title="Engagement by Commute"),
                   use_container_width=True)

    st.subheader("High-risk employee segments")
    seg = (f[f["BurnoutRisk"] == "High"].groupby(["Department", "JobRole"]).size()
           .reset_index(name="HighRiskEmployees").sort_values("HighRiskEmployees", ascending=False))
    st.dataframe(seg, use_container_width=True, hide_index=True)

# ---------------- Tab 3: Role & Career Stage ----------------
with tab3:
    role = f.groupby("JobRole")["EngagementIndex"].mean().sort_values().reset_index()
    st.plotly_chart(px.bar(role, x="EngagementIndex", y="JobRole", orientation="h",
                           title="Engagement by Job Role"), use_container_width=True)
    c1, c2 = st.columns(2)
    lvl = f.groupby("JobLevel")["EngagementIndex"].mean().reset_index()
    c1.plotly_chart(px.bar(lvl, x="JobLevel", y="EngagementIndex", title="Engagement by Job Level"),
                    use_container_width=True)
    ten = f.groupby("YearsAtCompany")["EngagementIndex"].mean().reset_index()
    c2.plotly_chart(px.line(ten, x="YearsAtCompany", y="EngagementIndex", markers=True,
                            title="Tenure vs Engagement Trend"), use_container_width=True)
    c3, c4 = st.columns(2)
    yr = f.groupby("YearsInCurrentRole")["EngagementIndex"].mean().reset_index()
    c3.plotly_chart(px.line(yr, x="YearsInCurrentRole", y="EngagementIndex", markers=True,
                            title="Years in Current Role vs Engagement"), use_container_width=True)
    stg = f.groupby("Stagnant")["EngagementIndex"].mean().reset_index()
    c4.plotly_chart(px.bar(stg, x="Stagnant", y="EngagementIndex", title="Stagnation-linked Disengagement"),
                    use_container_width=True)

# ---------------- Tab 4: Manager Action Panel ----------------
with tab4:
    low = f[f["EngagementIndex"] < threshold]
    st.metric("Low-engagement employees", f"{len(low):,}", help=f"Engagement < {threshold}")
    if low.empty:
        st.success("Is threshold par koi low-engagement employee nahi hai.")
    else:
        st.subheader("Low-engagement alerts")
        show = ["Department", "JobRole", "JobLevel", "YearsAtCompany", "OverTime", "WorkLifeBalance",
                "EngagementIndex", "BurnoutRisk"]
        alerts = low[show].sort_values("EngagementIndex").round(1)
        st.dataframe(alerts, use_container_width=True, hide_index=True)
        st.download_button("Download alerts (CSV)", alerts.to_csv(index=False), "low_engagement_alerts.csv")

        st.subheader("🎯 Priority intervention areas")
        pr = (f.assign(LowEng=(f["EngagementIndex"] < threshold).astype(int),
                       HighBurn=(f["BurnoutRisk"] == "High").astype(int))
              .groupby(["Department", "JobRole"])
              .agg(Employees=("EngagementIndex", "size"), AvgEngagement=("EngagementIndex", "mean"),
                   LowEngaged=("LowEng", "sum"), HighBurnout=("HighBurn", "sum"))
              .reset_index())
        pr["PriorityScore"] = (pr["LowEngaged"] + pr["HighBurnout"]) / pr["Employees"] * 100
        pr = pr.sort_values("PriorityScore", ascending=False).round(1)
        st.dataframe(pr, use_container_width=True, hide_index=True)

# ---------------- Tab 5: Engagement vs Attrition (contextual only) ----------------
with tab5:
    st.caption("Attrition is shown for context only; this project does not predict attrition.")
    att = f.assign(Status=f["Attrition"].map({0: "Stayed", 1: "Left"}))
    c1, c2 = st.columns(2)
    c1.plotly_chart(px.box(att, x="Status", y="EngagementIndex", title="Engagement: Stayed vs Left"),
                    use_container_width=True)
    c2.plotly_chart(px.bar(att.groupby("Status")["BurnoutScore"].mean().reset_index(),
                           x="Status", y="BurnoutScore", title="Avg Burnout Score: Stayed vs Left"),
                    use_container_width=True)
    st.dataframe(att.groupby("Status")[["EngagementIndex", "WorkLifeBalance", "WorkloadStress"]].mean().round(2))

with tab6:
    st.markdown("""### How the five KPIs are calculated
- **Engagement Index:** convert JobInvolvement, JobSatisfaction, EnvironmentSatisfaction and RelationshipSatisfaction from 1?4 to 0?1 using (rating ? 1)/3; average the four and multiply by 100.
- **Burnout Risk Score:** add the overtime flag (Yes=1) and low work-life balance flag (rating ?2=1); average employee scores (0?2).
- **Work-Life Balance Index:** average the validated WorkLifeBalance ratings (1?4).
- **Satisfaction Stability:** for each employee, calculate (1 ? population standard deviation of the four normalized engagement ratings / 0.5) ?100; then average.
- **Workload Stress:** travel scores are 0 for Non-Travel, 1 for Travel_Rarely and 2 for Travel_Frequently. Calculate ((travel score /2) + overtime flag)/2 ?100, then average.

Burnout levels are Low for score 0, Medium for score 1, and High for score 2. Invalid ratings become missing and are replaced by the column median. JobInvolvement is included among the four engagement dimensions to preserve the original dashboard definition; WorkLifeBalance is separate.

This is a sample HR dataset. These descriptive scores are indicators, not clinical assessments or causal evidence. Attrition is used only as context; there is no prediction model.
""")

st.caption("Built for Unified Mentor Internship | Dataset: HR Employee Attrition (sample data) | Built with Streamlit")
