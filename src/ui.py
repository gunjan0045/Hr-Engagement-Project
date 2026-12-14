"""Reusable presentation components for the HR analytics dashboard."""
from contextlib import contextmanager
from html import escape

import streamlit as st

BLUE = "#2563EB"
NAVY = "#0F172A"
RISK_COLORS = {"Low": "#16A34A", "Medium": "#F59E0B", "High": "#DC2626"}


def inject_css():
    st.html("""<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');
html, body, [data-testid=stApp], [data-testid=stAppViewContainer], button, input, textarea, select { font-family:'Poppins',sans-serif; }
[data-testid=stAppViewContainer] { background:#F8FAFC; color:#0F172A; }
[data-testid=stHeader] { background:transparent; height:0; pointer-events:none; }
[data-testid=stHeader] button { pointer-events:auto; }
#MainMenu, footer, [data-testid=stAppDeployButton] { display:none !important; }
[data-testid=stToolbar]:has([data-testid=stExpandSidebarButton]) { display:flex !important; }
[data-testid=stExpandSidebarButton] { background:white; border:1px solid #E2E8F0; border-radius:8px; margin:8px; }
[data-testid=stSidebarCollapsedControl] { background:#FFFFFF; border:1px solid #E2E8F0; border-radius:8px; }
[data-testid=stSidebarCollapseButton], [data-testid=stSidebarCollapseButton] button { visibility:visible !important; }
[data-testid=stSidebarCollapseButton] button { color:#CBD5E1; }
.block-container { padding:2rem; max-width:1800px; }
h1,h2,h3,h4,p,span,label { overflow-wrap:break-word; }
h1,h2,h3,h4 { font-family:'Poppins',sans-serif !important; letter-spacing:-0.025em; }
[data-testid=stSidebar] { background:#0F172A; border-right:1px solid #1E293B; min-width:300px; max-width:340px; }
[data-testid=stSidebar] [data-testid=stSidebarContent] { background:linear-gradient(165deg,#142543,#0F172A 54%); }
[data-testid=stSidebarHeader] { height:40px; padding:4px 14px; }
[data-testid=stSidebarUserContent] { padding:0 0 20px; }
[data-testid=stSidebar] [data-testid=stMarkdownContainer] { margin-bottom:0 !important; }
[data-testid=stSidebar] [data-testid=stElementContainer]:has(.sidebar-label, .filter-title, .view-pill, .sidebar-brand) { padding-bottom:12px; }
[data-testid=stSidebar] .filter-title { padding-bottom:9px; }
[data-testid=stSidebar] [data-testid=stVerticalBlock] { gap:10px; }
[data-testid=stSidebar] [data-testid=stWidgetLabel] p, [data-testid=stSidebar] summary p, .filter-title { font-size:.8rem; font-weight:500; color:#E2E8F0; }
[data-testid=stSidebar] [data-testid=stButton] button { background:#1E293B; border:1px solid #475569; color:#F8FAFC; }
[data-testid=stSidebar] [data-testid=stButton] button:hover { border-color:#60A5FA; background:#20385C; }
[data-testid=stSidebar] [data-testid=stDownloadButton] button p { font-size:.77rem; }
[data-testid=stSidebar] [data-testid=stTooltipIcon], [data-testid=stSidebar] [data-testid=stIconMaterial] { color:#93C5FD; }
[data-testid=stSidebar] p, [data-testid=stSidebar] label, [data-testid=stSidebar] summary, [data-testid=stSidebar] h2, [data-testid=stSidebar] h3, [data-testid=stSidebar] [data-testid=stWidgetLabel] { color:#F1F5F9 !important; }
[data-testid=stSidebar] [data-baseweb=select] > div { background:#1E293B; border-color:#334155; color:#F8FAFC; }
[data-testid=stSidebar] [data-baseweb=select] input { color:white !important; }
[data-testid=stSidebar] [data-baseweb=tag] { background:#334155; color:#F8FAFC; height:auto; max-width:100%; white-space:normal; padding:4px 7px; }
[data-testid=stSidebar] [data-baseweb=tag] span { white-space:normal !important; overflow:visible !important; text-overflow:clip !important; overflow-wrap:anywhere; }
[data-testid=stSidebar] [data-baseweb=tag] [role=presentation] { max-width:100%; }
[data-testid=stSidebar] [data-tag] { background:#334155; color:#F8FAFC; height:auto; max-width:100%; white-space:normal; padding:4px 7px; }
[data-testid=stSidebar] [data-tag] span { white-space:normal !important; overflow:visible !important; text-overflow:clip !important; overflow-wrap:anywhere; height:auto !important; max-width:100%; }
[data-testid=stSidebar] [data-tag] button { min-height:18px; height:18px; min-width:16px; padding:0; }
[data-testid=stSidebar] [data-testid=stExpander] details { background:#1C2C47; border:1px solid #334968; border-radius:10px; }
[data-testid=stSidebar] [data-testid=stExpander] summary:hover { background:#213858; }
[data-testid=stSidebar] [role=radiogroup] { display:flex; gap:6px; }
[data-testid=stSidebar] [role=radiogroup] label { flex:1; justify-content:center; background:#1E293B; border:1px solid #334155; border-radius:9px; padding:5px 6px; margin:0; }
[data-testid=stSidebar] [role=radiogroup] label:has(input:checked) { border-color:#60A5FA; background:#1E3A68; }
[data-testid=stSidebar] button { border-radius:10px; min-height:42px; height:auto; white-space:normal; }
.sidebar-brand { color:white; font-size:1.35rem; font-weight:700; margin-bottom:4px; }
.sidebar-brand span { color:#60A5FA; }
.sidebar-subtitle { color:#ADC1DC; font-size:.65rem; letter-spacing:.13em; padding-bottom:14px; border-bottom:1px solid #334968; }
.sidebar-label { color:#93C5FD; font-size:.66rem; letter-spacing:.14em; font-weight:600; margin:6px 0 0; }
.view-pill { background:#103438; border:1px solid #175050; border-radius:10px; color:#99F6E4; text-align:center; font-size:.78rem; padding:9px; line-height:1.6; }
.view-pill strong { color:#F0FDFA; }
.js-plotly-plot .hoverlayer .hovertext { filter:drop-shadow(0 3px 5px rgba(30,64,175,.15)); }
.hero { padding:32px 36px; background:linear-gradient(110deg,#0F172A 12%,#15347D 70%,#2563EB 130%); border-radius:20px; color:white; margin-bottom:10px; box-shadow:0 8px 30px rgba(15,23,42,.10); }
.hero .eyebrow { color:#93C5FD; font-size:.65rem; letter-spacing:.18em; text-transform:uppercase; font-weight:600; margin-bottom:12px; }
.hero h1 { color:white; font-size:clamp(1.65rem,2.2vw,2.6rem); line-height:1.3; font-weight:700; margin:0 0 14px; max-width:1000px; white-space:normal; }
.hero p { color:#CBD5E1; font-size:.88rem; line-height:1.8; max-width:900px; margin:0 0 22px; }
.hero-badges { display:flex; flex-wrap:wrap; gap:8px; }
.hero-badges span { background:rgba(255,255,255,.09); color:#E2E8F0; border:1px solid rgba(255,255,255,.15); border-radius:30px; padding:6px 11px; font-size:.65rem; line-height:1.6; }
.kpi-card { background:white; border:1px solid #E2E8F0; border-left:4px solid var(--status,#2563EB); border-radius:16px; box-shadow:0 4px 20px rgba(15,23,42,.06); padding:19px 16px; min-height:196px; height:100%; box-sizing:border-box; }
.st-key-kpi-row [data-testid=stMarkdown], .st-key-headline-row [data-testid=stMarkdown], .st-key-action-row [data-testid=stMarkdown] { height:100%; }
.st-key-action-row .kpi-value { font-size:clamp(1.2rem,1.5vw,1.8rem); letter-spacing:-.025em; overflow-wrap:normal; }
.status-good { --status:#16A34A; --tint:#F0FDF4; }
.status-bad { --status:#DC2626; --tint:#FEF2F2; }
.status-warning { --status:#F59E0B; --tint:#FFFBEB; }
.status-neutral { --status:#2563EB; --tint:#EFF6FF; }
.kpi-top { display:flex; justify-content:space-between; align-items:flex-start; gap:8px; }
.kpi-label { font-size:.72rem; color:#64748B; font-weight:500; line-height:1.65; min-height:38px; }
.kpi-icon { background:var(--tint,#EFF6FF); color:var(--status); width:28px; min-width:28px; height:28px; display:grid; place-items:center; border-radius:8px; font-size:.9rem; }
.kpi-value { font-weight:700; font-size:clamp(1.25rem,1.65vw,2rem); line-height:1.4; margin:8px 0 12px; letter-spacing:-.04em; overflow-wrap:anywhere; }
.kpi-status { display:inline-block; color:var(--status); background:var(--tint,#EFF6FF); padding:5px 8px; border-radius:7px; font-size:.62rem; font-weight:600; line-height:1.6; white-space:normal; }
[data-testid=stCaptionContainer], [data-testid=stCaptionContainer] p { color:#64748B; line-height:1.7; }
.st-key-page-nav { container-type:inline-size; background:#0D1932; border:1px solid #223859; border-radius:18px; padding:10px; box-shadow:0 5px 15px #0F172A14; margin-bottom:16px; }
.st-key-page-nav [data-testid=stVerticalBlock], .st-key-page-nav[data-testid=stVerticalBlock] { display:grid; grid-template-columns:repeat(8,minmax(0,1fr)); gap:7px; }
.st-key-page-nav a { display:flex !important; flex-direction:column; align-items:center; justify-content:center; gap:5px !important; height:66px; padding:4px !important; border-radius:12px !important; background:#162744 !important; border:1px solid #2A4163; color:#DFEAFE !important; text-decoration:none; }
.st-key-page-nav a p { color:inherit; font-size:clamp(10px,1.04cqw,13px); font-weight:500; white-space:nowrap; }
.st-key-page-nav a [data-testid=stIconMaterial] { font-size:22px; color:#7DD3FC; }
.st-key-page-nav a:hover, .st-key-page-nav a:focus-visible { background:#203E67 !important; border-color:#60A5FA; }
.st-key-page-nav a p, .st-key-page-nav a span:not([data-testid=stIconMaterial]) { color:#F1F5FF !important; }
@media(max-width:1290px) { .st-key-page-nav [data-testid=stVerticalBlock], .st-key-page-nav[data-testid=stVerticalBlock] { grid-template-columns:repeat(4,minmax(0,1fr)); } }
@media(max-width:570px) { .st-key-page-nav [data-testid=stVerticalBlock], .st-key-page-nav[data-testid=stVerticalBlock] { grid-template-columns:repeat(2,minmax(0,1fr)); } }
[data-testid=stVerticalBlockBorderWrapper]:has(.chart-heading), [data-testid=stVerticalBlockBorderWrapper]:has(.method-card), [data-testid=stVerticalBlockBorderWrapper]:has(.stPlotlyChart), [data-testid=stVerticalBlock]:has(> [data-testid=stElementContainer] .chart-heading), [data-testid=stVerticalBlock]:has(> [data-testid=stElementContainer] .method-card) { background:white; border-radius:16px; box-shadow:0 4px 20px rgba(15,23,42,.06); }
[data-testid=stVerticalBlockBorderWrapper] { border-color:#E2E8F0 !important; }
[data-testid=stVerticalBlock][data-test-border=true] { background:white; border-color:#E2E8F0; border-radius:16px; box-shadow:0 4px 20px rgba(15,23,42,.06); }
.chart-heading { padding:6px 4px 0; }
.chart-heading h3 { font-size:.95rem; line-height:1.6; font-weight:600; margin:0; white-space:normal; }
.chart-heading p { font-size:.7rem; color:#64748B; line-height:1.7; margin:5px 0 0; }
.insight { padding:18px 20px; border:1px solid #DBEAFE; border-left:4px solid #2563EB; border-radius:12px; background:#EFF6FF; font-size:.8rem; line-height:1.85; color:#1E3A8A; margin:0 0 12px; }
.insight.alert { background:#FFF7ED; border-color:#FED7AA; border-left-color:#FA582D; color:#9A3412; }
.insight.success { background:#F0FDF4; border-color:#BBF7D0; border-left-color:#16A34A; color:#166534; }
[data-testid=stAlert] { border-radius:14px; border:1px solid #DBEAFE; font-size:.82rem; }
[data-testid=stDataFrame] { border-radius:12px; }
.method-card { padding:10px; }
.method-card h3 { font-size:1rem; line-height:1.7; margin:0 0 10px; }
.method-card p { color:#64748B; font-size:.8rem; line-height:1.9; }
.method-card code { display:block; white-space:pre-wrap; overflow-wrap:anywhere; padding:14px; border-radius:10px; background:#F1F5F9; color:#1D4ED8; font-size:.78rem; line-height:1.9; }
@media (max-width:1500px) { .block-container { padding:1.4rem 1.4rem 2rem; } .hero { padding:26px; } .kpi-card { padding:16px 12px; min-height:204px; } }
@media (max-width:1100px) { .st-key-kpi-row [data-testid=stHorizontalBlock], .st-key-headline-row [data-testid=stHorizontalBlock], .st-key-action-row [data-testid=stHorizontalBlock] { flex-wrap:wrap !important; } .st-key-kpi-row [data-testid=stColumn], .st-key-headline-row [data-testid=stColumn], .st-key-action-row [data-testid=stColumn] { min-width:calc(50% - 1rem) !important; flex:1 1 calc(50% - 1rem) !important; } .kpi-value { font-size:1.7rem; } }
@media (max-width:900px) { [data-testid=stHorizontalBlock] { flex-wrap:wrap !important; } [data-testid=stColumn] { min-width:100% !important; flex:1 1 100% !important; } }
@media (max-width:640px) { .block-container { padding:1rem; } .hero { padding:23px 20px; } .kpi-card { min-height:170px; } .st-key-kpi-row [data-testid=stColumn], .st-key-headline-row [data-testid=stColumn], .st-key-action-row [data-testid=stColumn] { min-width:100% !important; flex:1 1 100% !important; } [data-testid=stTabs] [data-baseweb=tab] { flex:1 1 45%; } }
.block-container { padding-top:46px; }
body:has([data-testid=stExpandSidebarButton]) .block-container { padding-top:60px; }
</style>""")


def hero(title, subtitle, badges):
    pills = "".join(f"<span>{escape(str(b))}</span>" for b in badges)
    st.markdown(f'<section class="hero"><div class="eyebrow">WORKPULSE / EARLY-WARNING ANALYTICS</div><h1>{escape(title)}</h1><p>{escape(subtitle)}</p><div class="hero-badges">{pills}</div></section>', unsafe_allow_html=True)


def kpi_card(label, value, delta_text, status="neutral", help_text="", icon="&#9672;"):
    status = status if status in {"good", "bad", "warning", "neutral"} else "neutral"
    st.markdown(f'<article class="kpi-card status-{status}" data-label="{escape(label, quote=True)}" data-value="{escape(str(value), quote=True)}" title="{escape(help_text, quote=True)}"><div class="kpi-top"><div class="kpi-label">{escape(label)}</div><span class="kpi-icon" aria-hidden="true">{icon}</span></div><div class="kpi-value">{escape(str(value))}</div><span class="kpi-status">{escape(delta_text)}</span></article>', unsafe_allow_html=True)


def section_header(title, subtitle):
    st.subheader(title)
    st.caption(subtitle)


def insight_card(text, tone="info"):
    tone = tone if tone in {"alert", "success"} else "info"
    st.markdown(f'<div class="insight {tone}">{escape(text)}</div>', unsafe_allow_html=True)


@contextmanager
def chart_card(title, subtitle=""):
    with st.container(border=True):
        st.markdown(f'<div class="chart-heading"><h3>{escape(title)}</h3><p>{escape(subtitle)}</p></div>', unsafe_allow_html=True)
        yield


def render_chart(title, fig, caption, key, subtitle=""):
    with chart_card(title, subtitle):
        st.plotly_chart(fig, width="stretch", key=key, theme=None, config={"displayModeBar":False, "responsive":True})
        st.caption("What this shows: " + caption)


def methodology_card(title, formula, description):
    with st.container(border=True):
        st.markdown(f'<div class="method-card"><h3>{escape(title)}</h3><code>{escape(formula)}</code><p>{escape(description)}</p></div>', unsafe_allow_html=True)


def apply_chart_style(fig):
    fig.update_layout(
        template="plotly_white", title=None,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Poppins, sans-serif", size=12, color="#64748B"),
        margin=dict(l=50,r=20,t=30,b=50),
        colorway=[BLUE, "#0D9488", "#7C3AED", "#0284C7"],
        hoverlabel=dict(bgcolor="#FFFFFF", font_color="#1D4ED8", align="left",
                        font_family="Poppins, sans-serif", font_size=13, bordercolor="#93C5FD"),
        legend=dict(orientation="h", yanchor="bottom",y=1.04,xanchor="left",x=0,font_size=11),
        height=370,
    )
    for trace in fig.data:
        template = getattr(trace, "hovertemplate", None)
        if not template:
            continue
        lines = template.removesuffix("<extra></extra>").split("<br>")
        colors = ("#1D4ED8", "#0F766E", "#6D28D9", "#B45309")
        trace.hovertemplate = "<br>".join(
            f'<span style="color:{colors[i % len(colors)]}"><b>{line}</b></span>'
            for i, line in enumerate(lines)
        ) + "<extra></extra>"
        if trace.name in RISK_COLORS:
            trace.hoverlabel.bordercolor = RISK_COLORS[trace.name]
        elif trace.type == "pie":
            trace.hoverlabel.bordercolor = trace.marker.colors
    fig.update_xaxes(automargin=True, gridcolor="#E2E8F0", zeroline=False, title_standoff=18, tickfont_size=11)
    fig.update_yaxes(automargin=True, gridcolor="#E2E8F0", zeroline=False, title_standoff=18, tickfont_size=11)
    return fig
