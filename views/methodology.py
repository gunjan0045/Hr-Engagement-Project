from src import charts, ui
from src.context import get_context


def render():
    ctx = get_context()
    f = ctx.f
    raw = ctx.raw
    low = ctx.low
    high = ctx.high
    ui.section_header("Methodology", "Transparent formulas, validation rules, and guidance for interpreting this descriptive analysis.")
    formulas = [
        ("Engagement Index", "n = (rating - 1) / 3; employee score = mean(n) × 100", "Normalize JobInvolvement, JobSatisfaction, EnvironmentSatisfaction, and RelationshipSatisfaction. The KPI averages employee scores."),
        ("Burnout Risk Score", "OverTimeFlag + LowWLB", "Overtime Yes = 1; WorkLifeBalance ≤ 2 = 1. Scores range from 0 to 2; the KPI averages employee scores."),
        ("Work-Life Balance Index", "mean(WorkLifeBalance)", "Uses the original validated 1–4 rating scale. Work-life balance is separate from the four engagement dimensions."),
        ("Satisfaction Stability", "employee score = (1 - population_std(n) / 0.5) × 100", "The KPI averages employee scores. Higher values mean more consistent ratings; consistency does not necessarily imply high satisfaction."),
        ("Workload Stress", "employee score = ((TravelScore / 2) + OverTimeFlag) / 2 × 100", "TravelScore: 0 for Non-Travel, 1 for Travel_Rarely, 2 for Travel_Frequently. The KPI averages employee scores."),
        ("Risk rules & status thresholds", "Burnout: 0 = Low · 1 = Medium · 2 = High", "Green KPI guides: engagement ≥ 60, burnout < 1, work-life balance ≥ 3, stability ≥ 60, workload stress < 50. Red marks values outside these guides. Alert cut-off is separately adjustable. Status labels are not changes since a prior period."),
        ("Data quality & interpretation", f"{len(raw):,} sample records · {len(raw.columns)} original fields", "Invalid ratings become missing and are filled with the column median. This is sample data, not verified Palo Alto Networks employee data. These equally weighted, descriptive indicators are not validated psychological scales or clinical assessments. Comparisons do not establish causation. No prediction model is fitted. Small groups can be volatile; hover charts for group sizes."),
        ("Chart & priority guidance", "PriorityScore = (low-engagement flags + High-burnout flags) / employees × 100", "Priority ranges from 0 to 200 because flags overlap. Trend smoothing equally weights three observed year groups, not a forecast or confidence interval. The distribution curve is descriptive density smoothing. All comparisons reflect current filters."),
    ]
    for title, formula, description in formulas:
        ui.methodology_card(title, formula, description)


if __name__ == "__main__":
    render()
