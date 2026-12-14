# This page lets a user enter a customer ID and retrieve the assigned segment.
# The chart uses different units for its three metrics, 
# so it is useful for a quick inspection, not for directly comparing their magnitudes.
import streamlit as st
import pandas as pd
import plotly.express as px

from api_client import api

st.set_page_config(
    page_title="Customer Segmentation",
    layout="wide"
)

st.title("Customer Segmentation")

customer_id = st.text_input(
    "Enter customer ID",
    placeholder="Enter an H&M customer ID"
)

if st.button("Analyse customer", type="primary"):

    if not customer_id.strip():

        st.warning("Please enter a customer ID.")

    else:

        try:

            result = api.get_customer_segment(
                customer_id.strip()
            )

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Segment", result["segment_id"])
            col2.metric("Recency", result["recency"])
            col3.metric("Frequency", result["frequency"])
            col4.metric("Monetary", round(result["monetary"], 2))

            st.subheader("Customer profile")

            profile_df = pd.DataFrame({
                "Metric": [
                    "Recency",
                    "Frequency",
                    "Monetary"
                ],
                "Value": [
                    result["recency"],
                    result["frequency"],
                    result["monetary"]
                ]
            })

            fig = px.bar(
                profile_df,
                x="Metric",
                y="Value",
                title="Customer purchasing behaviour"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        except RuntimeError as exc:

            st.error(str(exc))