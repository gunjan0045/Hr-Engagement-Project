from src import charts, ui
from src.context import get_context, chart


def render():
    ctx = get_context()

    ui.section_header("Deep Dive", "Compare engagement by overtime, business travel and commute distance.")
    for builder, title, key in [(charts.overtime_engagement, "Engagement & overtime", "overtime-chart"), (charts.travel_engagement, "Engagement & business travel", "travel-chart"), (charts.commute_engagement, "Engagement & commute", "commute-chart")]:
        chart(title, builder, "Average engagement by group; hover for scores and headcounts. Comparisons do not imply causation.", key)


if __name__ == "__main__":
    render()
