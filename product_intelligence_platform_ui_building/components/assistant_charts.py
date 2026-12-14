# This file will contain the chart-selection logic. 
# It will inspect column names and data types, then choose a chart where the data supports one.

import pandas as pd
import plotly.express as px
import streamlit as st

# Columns that identify records rather than represent measurements.
IDENTIFIER_COLUMNS = {
    "customer_id",
    "article_id",
    "product_id",
    "transaction_id",
    "id",
}

DATE_KEYWORDS = ("date", "day", "month", "year", "time")

ACTUAL_KEYWORDS = ("actual", "units_sold", "daily_demand")
PREDICTION_KEYWORDS = ("prediction", "predicted", "forecast")

def _find_date_column(df: pd.DataFrame):
    """Find a column that likely represents a date."""

    for column in df.columns:
        name = str(column).lower()

        if any(keyword in name for keyword in DATE_KEYWORDS):
            converted = pd.to_datetime(
                df[column],
                errors="coerce",
            )

            if converted.notna().sum() > 0:
                return column

    return None

def _numeric_columns(df: pd.DataFrame):
    """Return numeric measurement columns, excluding identifiers."""

    columns = []

    for column in df.select_dtypes(include="number").columns:
        if str(column).lower() not in IDENTIFIER_COLUMNS:
            columns.append(column)

    return columns

def render_assistant_chart(df: pd.DataFrame):
    """Choose and render a chart when the result supports one."""

    if df.empty or len(df.columns) < 2:
        return

    data = df.copy()

    numeric_columns = _numeric_columns(data)
    date_column = _find_date_column(data)

    # Convert the selected date column for plotting.
    if date_column is not None:
        data[date_column] = pd.to_datetime(
            data[date_column],
            errors="coerce",
        )

        data = data.dropna(subset=[date_column])

    if data.empty:
        return

    # 1. Time-series chart
    if date_column is not None and numeric_columns:

        actual_column = next(
            (
                col for col in numeric_columns
                if any(
                    keyword in str(col).lower()
                    for keyword in ACTUAL_KEYWORDS
                )
            ),
            None,
        )

        prediction_column = next(
            (
                col for col in numeric_columns
                if any(
                    keyword in str(col).lower()
                    for keyword in PREDICTION_KEYWORDS
                )
            ),
            None,
        )

        # Actual vs predicted demand
        if actual_column and prediction_column:
            chart_df = data.sort_values(date_column)

            fig = px.line(
                chart_df,
                x=date_column,
                y=[actual_column, prediction_column],
                markers=True,
                title="Actual vs predicted values",
                labels={
                    "value": "Value",
                    "variable": "Metric",
                    date_column: "Date",
                },
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
            )
            return

        # Single or multiple numeric time-series measures
        fig = px.line(
            data.sort_values(date_column),
            x=date_column,
            y=numeric_columns[:4],
            markers=True,
            title="Values over time",
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )
        return

    # 2. Category versus numeric measure
    categorical_columns = [
        col for col in data.columns
        if col not in numeric_columns
        and col != date_column
        and data[col].nunique(dropna=True) > 1
    ]

    if categorical_columns and numeric_columns:

        category_column = categorical_columns[0]
        measure_column = numeric_columns[0]

        # Keep charts readable when there are many categories.
        chart_df = (
            data[[category_column, measure_column]]
            .dropna()
            .sort_values(measure_column, ascending=False)
            .head(20)
        )

        if chart_df.empty:
            return

        fig = px.bar(
            chart_df,
            x=measure_column,
            y=category_column,
            orientation="h",
            title=f"{measure_column} by {category_column}",
            labels={
                measure_column: measure_column.replace("_", " ").title(),
                category_column: category_column.replace("_", " ").title(),
            },
        )

        fig.update_layout(
            yaxis={"categoryorder": "total ascending"},
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )