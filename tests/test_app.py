"""Validate the redesigned dashboard using actual Streamlit widget reruns."""
import json
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest
from src.metrics import build_metrics

ROOT = Path(__file__).resolve().parents[1]

class Cards(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cards = {}
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "article" and "data-label" in attrs:
            self.cards[attrs["data-label"]] = attrs

def cards(app):
    parser = Cards()
    for block in app.markdown:
        parser.feed(block.value)
    return parser.cards

def widget(widgets, label):
    return next(w for w in widgets if w.label == label)

@pytest.fixture(scope="module")
def metrics():
    return build_metrics(pd.read_csv(ROOT / "data/employee_data.csv"))

def app_test():
    return AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()

def visit(app, name):
    app.switch_page(f"views/{name}.py").run()
    assert not app.exception and not app.error


def assert_filtered_metrics(app, expected, threshold=50):
    assert not app.exception, [e.message for e in app.exception]
    assert not app.error
    assert app.subheader[0].value == "Executive Summary"
    shown = cards(app)
    for label, column, cutoff, high_good, value in [
        ("Engagement Index", "EngagementIndex", 60, True, f"{expected.EngagementIndex.mean():.1f} / 100"),
        ("Burnout Risk Score", "BurnoutScore", 1, False, f"{expected.BurnoutScore.mean():.2f} / 2"),
        ("Work-Life Balance Index", "WorkLifeBalance", 3, True, f"{expected.WorkLifeBalance.mean():.2f} / 4"),
        ("Satisfaction Stability", "SatisfactionStability", 60, True, f"{expected.SatisfactionStability.mean():.1f} / 100"),
        ("Workload Stress", "WorkloadStress", 50, False, f"{expected.WorkloadStress.mean():.1f} / 100"),
    ]:
        assert shown[label]["data-value"] == value
        mean = expected[column].mean()
        good = mean >= cutoff if high_good else mean < cutoff
        assert ("status-good" if good else "status-bad") in shown[label]["class"]
        assert shown[label]["title"]
    visit(app, "manager_actions")
    shown = cards(app)
    assert shown["Low-engagement employees"]["data-value"] == f"{expected.EngagementIndex.lt(threshold).sum():,}"
    assert shown["High-burnout employees"]["data-value"] == f"{expected.BurnoutRisk.eq('High').sum():,}"
    assert any(f"Employees in view: **{len(expected):,}**" in c.value for c in app.caption)
    assert any(b.proto.label == "Download filtered data (CSV)" for b in app.sidebar.get("download_button"))
    text = unescape(" ".join(block.value for block in app.markdown))
    risk = expected.assign(HighBurn=expected.BurnoutRisk.eq("High")).groupby("Department").HighBurn.mean()
    if risk.max() > 0:
        assert risk.idxmax() in text and f"{risk.max():.1%}" in text
    else:
        assert "No High-burnout employees" in text
    assert expected.groupby("JobRole").EngagementIndex.mean().idxmin() in text
    assert "Overtime minus non-overtime" in text or "both groups" in text

def test_default_filters_and_chart_labels(metrics):
    app = app_test()
    assert_filtered_metrics(app, metrics)
    figures = []
    for name, heading in zip(["overview","engagement","burnout","roles_career","deep_dive","manager_actions","attrition_context","methodology"], ["Executive Summary","Engagement Health","Burnout Risk","Role & Career Stage","Deep Dive","Manager Action Panel","Engagement vs Attrition","Methodology"]):
        visit(app, name)
        assert app.subheader[0].value == heading and app.caption
        charts = app.get("plotly_chart")
        assert len([c for c in app.caption if c.value.startswith("What this shows:")]) == len(charts)
        figures.extend(charts)
    assert len(figures) == 22
    for chart in figures:
        fig = json.loads(chart.proto.spec)
        assert not fig["layout"].get("title", {}).get("text")
        kinds = {trace["type"] for trace in fig["data"]}
        if not kinds.intersection({"pie", "indicator", "scatterpolar", "treemap"}):
            assert fig["layout"]["xaxis"]["title"]["text"]
            assert fig["layout"]["yaxis"]["title"]["text"]
        for trace in fig["data"]:
            if trace["type"] != "indicator":
                assert trace.get("hovertemplate")
        if "pie" in kinds:
            pie = fig["data"][0]
            assert dict(zip(pie["labels"], pie["marker"]["colors"])) == {"Low": "#16A34A", "Medium": "#F59E0B", "High": "#DC2626"}

@pytest.mark.parametrize("scenario", ["sales", "overtime", "threshold_zero", "threshold_hundred", "tenure_zero_one"])
def test_requested_filter_cases(scenario, metrics):
    app = app_test()
    expected, threshold = metrics, 50
    if scenario == "sales":
        widget(app.sidebar.multiselect, "Department").set_value(["Sales"])
        expected = metrics[metrics.Department.eq("Sales")]
    elif scenario == "overtime":
        widget(app.sidebar.radio, "Overtime").set_value("Only Overtime")
        expected = metrics[metrics.OverTimeFlag.eq(1)]
    elif scenario.startswith("threshold_"):
        threshold = 0 if scenario == "threshold_zero" else 100
        widget(app.sidebar.slider, "Engagement threshold (low-engagement cut-off)").set_value(threshold)
    else:
        widget(app.sidebar.slider, "Tenure range (years at company)").set_value((0, 1))
        expected = metrics[metrics.YearsAtCompany.between(0, 1)]
    app.run()
    assert_filtered_metrics(app, expected, threshold)
    if threshold == 0:
        assert app.success

@pytest.mark.parametrize("empty_filter", ["Department", "Job Role"])
def test_empty_result_is_friendly(empty_filter):
    app = app_test()
    if empty_filter == "Job Role":
        widget(app.sidebar.checkbox, "Select all roles").uncheck().run()
    widget(app.sidebar.multiselect, empty_filter).set_value([]).run()
    assert not app.exception and not app.error
    assert any("No employees match these filters" in box.value for box in app.info)
    assert not cards(app)
    assert any(b.proto.label == "Download filtered data (CSV)" for b in app.sidebar.get("download_button"))

def test_combined_filters_without_high_burnout(metrics):
    app = app_test()
    widget(app.sidebar.multiselect, "Department").set_value(["Sales"])
    widget(app.sidebar.radio, "Overtime").set_value("No Overtime")
    widget(app.sidebar.slider, "Tenure range (years at company)").set_value((0, 1))
    app.run()
    expected = metrics[metrics.Department.eq("Sales") & metrics.OverTimeFlag.eq(0) & metrics.YearsAtCompany.between(0, 1)]
    assert_filtered_metrics(app, expected)

def test_reset_restores_all_filters(metrics):
    app = app_test()
    widget(app.sidebar.multiselect, "Department").set_value([]).run()
    widget(app.sidebar.button, "Reset filters").click().run()
    assert_filtered_metrics(app, metrics)
    assert widget(app.sidebar.checkbox, "Select all roles").value

def test_role_selection_and_department_change(metrics):
    app = app_test()
    widget(app.sidebar.checkbox, "Select all roles").uncheck().run()
    widget(app.sidebar.multiselect, "Job Role").set_value(["Sales Executive"]).run()
    assert_filtered_metrics(app, metrics[metrics.JobRole.eq("Sales Executive")])
    visit(app, "overview")
    widget(app.sidebar.multiselect, "Department").set_value(["Human Resources"]).run()
    assert not app.exception
    assert widget(app.sidebar.multiselect, "Job Role").value == []
    widget(app.sidebar.checkbox, "Select all roles").check().run()
    assert_filtered_metrics(app, metrics[metrics.Department.eq("Human Resources")])


def test_sales_survives_navigation(metrics):
    app = app_test()
    widget(app.sidebar.multiselect, "Department").set_value(["Sales"]).run()
    visit(app, "burnout")
    assert widget(app.sidebar.multiselect, "Department").value == ["Sales"]
    visit(app, "overview")
    assert_filtered_metrics(app, metrics[metrics.Department.eq("Sales")])
