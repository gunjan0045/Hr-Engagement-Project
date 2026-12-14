"""WorkPulse: presentation over the shared employee metric pipeline."""
from pathlib import Path
import pandas as pd
import streamlit as st
from src import ui
from src.metrics import build_metrics

st.set_page_config(page_title="WorkPulse | Early-warning HR analytics", page_icon="💓", layout="wide")
ui.inject_css()
DATA_FILE = Path(__file__).parent / "data" / "employee_data.csv"
FOOTER = "Built for Unified Mentor Internship | Dataset: HR Employee Attrition (sample data) | Built with Streamlit"
from types import SimpleNamespace
from views.overview import render as overview

pages = [
    # Streamlit reserves / for the default page. Keep /overview addressable too.
    st.Page(overview, title="Overview", default=True, url_path="home", visibility="hidden"),
    st.Page("views/overview.py", title="Overview", url_path="overview"),
    st.Page("views/engagement.py", title="Engagement", url_path="engagement"),
    st.Page("views/burnout.py", title="Burnout", url_path="burnout"),
    st.Page("views/roles_career.py", title="Roles & Career", url_path="roles"),
    st.Page("views/deep_dive.py", title="Deep Dive", url_path="deep-dive"),
    st.Page("views/manager_actions.py", title="Manager Actions", url_path="manager-actions"),
    st.Page("views/attrition_context.py", title="Attrition", url_path="attrition"),
    st.Page("views/methodology.py", title="Methodology", url_path="methodology"),
]
pg = st.navigation(pages, position="hidden")
icons = ("dashboard", "favorite", "local_fire_department", "work", "query_stats",
         "assignment_turned_in", "group_remove", "menu_book")
active_index = next((i for i, item in enumerate(pages[1:], 1) if item.url_path == pg.url_path), 1)
st.html(f"""<style>
.st-key-page-nav [data-testid=stElementContainer]:nth-child({active_index}) a {{
    background:linear-gradient(115deg,#0284D7,#2458EA) !important;
    border-color:#38BDF8; box-shadow:0 3px 14px #0284C74D;
}}
</style>""")
with st.container(key="page-nav"):
    for page, icon in zip(pages[1:], icons):
        st.page_link(page, icon=f":material/{icon}:", width="stretch")

@st.cache_data
def load_file(path):
    return pd.read_csv(path)

cached_build_metrics = st.cache_data(build_metrics)
with st.spinner("Preparing your workforce insights…"):
    if DATA_FILE.exists():
        raw = load_file(DATA_FILE)
    else:
        st.warning("Dataset not found. Upload a CSV or place it at data/employee_data.csv.")
        upload = st.file_uploader("Upload employee CSV", type="csv")
        if upload is None:
            st.caption(FOOTER)
            st.stop()
        raw = pd.read_csv(upload)
    df = cached_build_metrics(raw)

ten_min, ten_max = int(df.YearsAtCompany.min()), int(df.YearsAtCompany.max())

def reset_filters():
    for key in ("departments", "roles", "all_roles", "overtime", "threshold", "tenure"):
        st.session_state.pop(key, None)

with st.sidebar:
    st.markdown('<div class="sidebar-brand">◈ Work<span>Pulse</span></div><div class="sidebar-subtitle">Early-warning HR analytics</div>', unsafe_allow_html=True)
    departments = sorted(df.Department.unique())
    st.markdown('<div class="sidebar-label">WORKFORCE</div>', unsafe_allow_html=True)
    selected = st.session_state.get("departments", departments)
    with st.expander(f"Departments · {len(selected)} of {len(departments)}", icon=":material/domain:"):
        depts = st.multiselect("Department", departments, default=departments, key="departments", label_visibility="collapsed")
    roles_avail = sorted(df.loc[df.Department.isin(depts), "JobRole"].unique())
    selected_roles = roles_avail if st.session_state.get("all_roles", True) else st.session_state.get("roles", [])
    count = len(set(selected_roles).intersection(roles_avail))
    with st.expander(f"Job roles · {count} of {len(roles_avail)}", icon=":material/work_outline:"):
        all_roles = st.checkbox("Select all roles", value=True, key="all_roles")
        if all_roles:
            st.session_state["roles"] = roles_avail
        elif "roles" in st.session_state:
            st.session_state["roles"] = [r for r in st.session_state["roles"] if r in roles_avail]
        roles = st.multiselect("Job Role", roles_avail, key="roles", disabled=all_roles, label_visibility="collapsed")
    if ten_min == ten_max:
        tenure = (ten_min, ten_max)
        st.caption(f"Tenure: {ten_min} years for all employees.")
    else:
        tenure = st.slider("Tenure range (years at company)", ten_min, ten_max, (ten_min, ten_max), key="tenure", help="Include employees whose tenure falls within this range.")
    st.markdown('<div class="sidebar-label">WORKLOAD &amp; ALERTS</div>', unsafe_allow_html=True)
    overtime = st.radio("Overtime", ["All", "Only Overtime", "No Overtime"], horizontal=True, key="overtime",
                        format_func=lambda value: {"Only Overtime": "Yes", "No Overtime": "No"}.get(value, value))
    st.markdown('<div class="filter-title">Low engagement cut-off</div>', unsafe_allow_html=True)
    threshold = st.slider("Engagement threshold (low-engagement cut-off)", 0, 100, 50, key="threshold", label_visibility="collapsed")
    st.button("Reset filters", on_click=reset_filters, width="stretch", icon=":material/restart_alt:")

f = df[df.Department.isin(depts) & df.JobRole.isin(roles) & df.YearsAtCompany.between(*tenure)]
if overtime != "All":
    f = f[f.OverTimeFlag.eq(1 if overtime == "Only Overtime" else 0)]
with st.sidebar:
    st.markdown(f'<div class="view-pill"><strong>{len(f):,}</strong> of {len(df):,} employees in view</div>', unsafe_allow_html=True)
    st.download_button("Download filtered data (CSV)", f.to_csv(index=False).encode("utf-8"), "filtered_employee_data.csv", mime="text/csv", type="primary", width="stretch", icon=":material/download:")

if pg.url_path in ("", "overview"):
    ui.hero("Employee Engagement, Satisfaction & Burnout Diagnostics", "Explore engagement, spot workload pressure and see which teams may need support.", [f"{len(df):,} employees", f"{len(departments)} departments", f"{df.JobRole.nunique()} job roles", "Sample HR dataset"])
if f.empty:
    ui.insight_card("◎ No employees match these filters. Select a department or job role, widen the tenure range, or use Reset filters.")
    st.info("No employees match these filters. Try selecting a department or job role, or widening the tenure range.")
    st.caption(FOOTER)
    st.stop()

if pg.url_path in ("", "overview"):
    engagement, burnout, wlb, stability, workload = (f[c].mean() for c in ["EngagementIndex", "BurnoutScore", "WorkLifeBalance", "SatisfactionStability", "WorkloadStress"])
    kpis = [
        ("Engagement Index", f"{engagement:.1f} / 100", "Good (≥ 60)" if engagement >= 60 else "Below target (< 60)", engagement >= 60, "Mean of ((rating - 1) / 3) across four engagement dimensions × 100.", "&#9672;"),
        ("Burnout Risk Score", f"{burnout:.2f} / 2", "Lower risk (< 1)" if burnout < 1 else "Elevated (≥ 1)", burnout < 1, "Mean of OverTimeFlag + (WorkLifeBalance ≤ 2), on a 0–2 scale.", "&#9873;"),
        ("Work-Life Balance Index", f"{wlb:.2f} / 4", "Good (≥ 3)" if wlb >= 3 else "Below target (< 3)", wlb >= 3, "Mean validated WorkLifeBalance rating, on the original 1–4 scale.", "&#9825;"),
        ("Satisfaction Stability", f"{stability:.1f} / 100", "Consistent (≥ 60)" if stability >= 60 else "Mixed ratings (< 60)", stability >= 60, "Mean of (1 - population std of four normalized ratings / 0.5) × 100.", "&#9788;"),
        ("Workload Stress", f"{workload:.1f} / 100", "Lower load (< 50)" if workload < 50 else "Elevated (≥ 50)", workload < 50, "Mean of ((TravelScore / 2) + OverTimeFlag) / 2 × 100.", "&#8645;"),
    ]
    with st.container(key="kpi-row"):
        for column, (label, value, status, good, formula, icon) in zip(st.columns(5), kpis):
            with column:
                ui.kpi_card(label, value, status, "good" if good else "bad", formula, icon)
st.caption(f"Employees in view: **{len(f):,}** of {len(df):,} · All insights reflect your filters · Status pills use fixed guide thresholds")

low = f[f.EngagementIndex.lt(threshold)]
high = f[f.BurnoutRisk.eq("High")]
department_engagement = f.groupby("Department").EngagementIndex.mean()
role_engagement = f.groupby("JobRole").EngagementIndex.mean()
department_risk = f.assign(HighBurn=f.BurnoutRisk.eq("High")).groupby("Department").HighBurn.agg(["mean", "sum", "size"])
priority_department = department_risk["mean"].idxmax() if len(high) else department_engagement.idxmin()
highest = department_risk.loc[priority_department]
overtime_scores = f.groupby("OverTimeFlag").EngagementIndex.mean()
gap = overtime_scores[1] - overtime_scores[0] if {0, 1}.issubset(overtime_scores.index) else None
gap_text = f"Overtime minus non-overtime engagement: {gap:+.2f} points." if gap is not None else "Overtime engagement gap unavailable: both groups must be in the filtered data."
recommendations = [
    f"Review workloads and overtime in {priority_department}: the highest High-burnout share is {highest['mean']:.1%} ({int(highest['sum'])} of {int(highest['size'])} employees)." if len(high) else "No High-burnout employees in this selection; maintain regular workload and work-life balance check-ins.",
    f"Start listening sessions with {role_engagement.idxmin()}, the role with the lowest average engagement ({role_engagement.min():.1f}/100).",
    f"Review overtime practices alongside manager check-ins. {gap_text}" if gap is not None else f"Compare overtime groups with a broader selection. {gap_text}",
]

st.session_state.dashboard = SimpleNamespace(
    f=f,
    df=df,
    raw=raw,
    threshold=threshold,
    low=low,
    high=high,
    priority_department=priority_department,
    department_engagement=department_engagement,
    gap_text=gap_text,
    recommendations=recommendations,
)
pg.run()
st.caption(FOOTER)
