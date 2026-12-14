# This keeps metrics formatting consistent across dashboard pages.
import streamlit as st

def show_metric(label, value, help_text=None):

    st.metric(
        label=label,
        value=value,
        help=help_text
    )