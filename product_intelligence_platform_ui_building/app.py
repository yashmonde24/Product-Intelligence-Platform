# The main page intentionally uses a small set of static platform descriptions. 
# The actual KPIs will be populated from the API as we add summary endpoints.

import streamlit as st

from api_client import api
from components.metrics import show_metric

st.set_page_config(
    page_title="Product Intelligence Platform",
    page_icon="",
    layout="wide"
)

st.title("Product Intelligence Platform")

st.caption(
    "Customer analytics, personalized recommendations "
    "and product demand insights."
)

# API status
try:

    health = api.get_health()

    st.success(
        f"API status: {health.get('status', 'unknown')}"
    )

except RuntimeError as exc:

    st.error(str(exc))

st.divider()

st.subheader("Platform capabilities")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### Customer intelligence")
    st.write(
        "Explore RFM-based customer segments "
        "and purchasing behaviour."
    )

with col2:
    st.markdown("### Product recommendations")
    st.write(
        "Retrieve personalized product recommendations "
        "generated using collaborative filtering."
    )

with col3:
    st.markdown("### Demand analysis")
    st.write(
        "Compare historical actual demand "
        "against model predictions."
    )

st.divider()

st.info(
    "Use the pages in the sidebar to explore each "
    "analytics module."
)