"""Per-session data and presentation helpers shared by dashboard pages."""
import streamlit as st
from src import ui


def get_context():
    return st.session_state.dashboard


def actions_card():
    recommendations = get_context().recommendations
    with ui.chart_card("Recommended actions", "Three practical next steps based on this selection"):
        for i, text in enumerate(recommendations, 1):
            ui.insight_card(f"{i:02d} · {text}", "alert" if i == 1 and len(get_context().high) else "info")

def chart(title, builder, caption, key, column=None):
    with column if column is not None else st.container():
        ui.render_chart(title, builder(get_context().f), caption, key)
