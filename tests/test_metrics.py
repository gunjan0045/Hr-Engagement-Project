"""Regression checks for metrics from the supplied employee dataset."""

from pathlib import Path

import pandas as pd
import pytest

from src.metrics import SAT_COLS, build_metrics

ROOT = Path(__file__).resolve().parents[1]
NEW_COLUMNS = [
    "EngagementIndex", "SatisfactionStability", "OverTimeFlag", "LowWLB",
    "BurnoutScore", "BurnoutRisk", "TravelScore", "WorkloadStress",
    "CommuteBand", "Stagnant",
]


@pytest.fixture(scope="module")
def employees():
    return pd.read_csv(ROOT / "data" / "employee_data.csv")


@pytest.fixture(scope="module")
def metrics(employees):
    return build_metrics(employees)


def test_row_count_is_preserved(employees, metrics):
    assert len(employees) == len(metrics) == 1470
    assert metrics.index.equals(employees.index)


def test_engagement_index_is_in_range(metrics):
    assert metrics["EngagementIndex"].between(0, 100).all()


def test_burnout_score_is_in_range(metrics):
    assert metrics["BurnoutScore"].between(0, 2).all()
    assert metrics["BurnoutScore"].isin([0, 1, 2]).all()


def test_burnout_risk_labels(metrics):
    assert set(metrics["BurnoutRisk"].unique()) == {"Low", "Medium", "High"}
    expected = metrics["BurnoutScore"].map({0: "Low", 1: "Medium", 2: "High"})
    pd.testing.assert_series_equal(metrics["BurnoutRisk"], expected, check_names=False)


def test_new_columns_have_no_missing_values(metrics):
    assert set(NEW_COLUMNS).issubset(metrics.columns)
    assert not metrics[NEW_COLUMNS].isna().any().any()


def test_input_is_not_mutated(employees):
    before = employees.copy(deep=True)
    result = build_metrics(employees)
    assert result is not employees
    pd.testing.assert_frame_equal(employees, before)


def test_known_endpoints_and_risk_levels(employees):
    sample = employees.iloc[:3].copy()
    for column in SAT_COLS:
        sample[column] = [1, 4, 4]
    sample["WorkLifeBalance"] = [4, 4, 2]
    sample["OverTime"] = ["No", "Yes", "Yes"]
    result = build_metrics(sample)
    assert result["EngagementIndex"].tolist() == [0.0, 100.0, 100.0]
    assert result["SatisfactionStability"].tolist() == [100.0, 100.0, 100.0]
    assert result["BurnoutScore"].tolist() == [0, 1, 2]
    assert result["BurnoutRisk"].tolist() == ["Low", "Medium", "High"]


@pytest.mark.parametrize("dtype", [object, "str", "string"])
def test_yes_no_attrition_is_converted(employees, dtype):
    sample = employees.iloc[:3].copy()
    sample["Attrition"] = pd.Series(["No", "Yes", " No "], index=sample.index, dtype=dtype)
    result = build_metrics(sample)
    assert result["Attrition"].tolist() == [0, 1, 0]


@pytest.mark.parametrize("column", SAT_COLS + ["WorkLifeBalance"])
def test_invalid_ratings_are_imputed_with_valid_median(employees, column):
    sample = employees.iloc[:5].copy()
    sample[column] = [0, 5, None, 2, 4]
    result = build_metrics(sample)
    assert result[column].tolist() == [3.0, 3.0, 3.0, 2.0, 4.0]
    assert not result[NEW_COLUMNS].isna().any().any()
