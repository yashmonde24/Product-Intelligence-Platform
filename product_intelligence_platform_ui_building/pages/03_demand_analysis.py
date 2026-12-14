# This page continue to call the endpoint evaluation. 
# It does not describe the historical test predictions as future demand forecast.
import streamlit as st
import pandas as pd
import plotly.express as px

from api_client import api

st.set_page_config(
    page_title="Demand Analysis",
    layout="wide"
)

st.title("Product Demand Analysis")

st.caption(
    "Historical test-period actual demand versus "
    "XGBoost predictions."
)

article_id = st.text_input(
    "Enter article ID",
    placeholder="Enter an H&M article ID"
)

limit = st.slider(
    "Number of historical days",
    min_value=7,
    max_value=90,
    value=28
)

if st.button("Analyse demand", type="primary"):

    if not article_id.strip():

        st.warning("Please enter an article ID.")

    else:

        try:

            result = api.get_demand_evaluation(
                article_id.strip(),
                limit
            )

            df = pd.DataFrame(result)

            if df.empty:

                st.info("No evaluation data found.")

            else:

                df["forecast_date"] = pd.to_datetime(
                    df["forecast_date"]
                )

                df = df.sort_values("forecast_date")

                st.subheader("Actual vs predicted demand")

                fig = px.line(
                    df,
                    x="forecast_date",
                    y=["actual_units", "predicted_units"],
                    markers=True,
                    labels={
                        "value": "Units sold",
                        "forecast_date": "Date",
                        "variable": "Series"
                    }
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                st.subheader("Evaluation records")

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )

        except RuntimeError as exc:

            st.error(str(exc))