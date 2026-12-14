# This displays the product IDs, names, product types, scores and ranking returned by the ALS model.
import streamlit as st
import pandas as pd

from api_client import api

st.set_page_config(
    page_title="Product Recommendations",
    layout="wide"
)

st.title("Personalized Product Recommendations")

customer_id = st.text_input(
    "Customer ID",
    placeholder="Enter customer ID"
)

limit = st.slider(
    "Number of recommendations",
    min_value=1,
    max_value=20,
    value=10
)

if st.button("Get recommendations", type="primary"):

    if not customer_id.strip():

        st.warning("Enter a customer ID first.")

    else:

        try:

            result = api.get_recommendations(
                customer_id.strip(),
                limit
            )

            recommendations = pd.DataFrame(
                result["recommendations"]
            )

            if recommendations.empty:

                st.info("No recommendations available.")

            else:

                st.subheader(
                    f"Recommendations for {customer_id}"
                )

                st.dataframe(
                    recommendations,
                    use_container_width=True,
                    hide_index=True
                )

        except RuntimeError as exc:

            st.error(str(exc))