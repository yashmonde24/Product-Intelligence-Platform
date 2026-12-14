"""
How the validator protects the database
- Rejects INSERT, UPDATE, DELETE, DROP, and other non-query statements.
- Rejects multiple SQL statements in one response.
- Checks physical table references against the allowlist, including references inside CTEs and subqueries.
- Requires fully qualified table names.
- Adds LIMIT 500 when missing and reduces larger limits to 500.
- Rejects table-valued functions and dynamic table references.
This is an application-level check. 
"""

from __future__ import annotations

import sqlglot
from sqlglot import exp


ALLOWED_TABLES = {
    "product_intelligence_platform.gold.dim_product",
    "product_intelligence_platform.gold.dim_customer",
    "product_intelligence_platform.gold.dim_date",
    "product_intelligence_platform.gold.dim_sales_channel",
    "product_intelligence_platform.gold.fact_transactions",
    "product_intelligence_platform.gold.product_performance",
    "product_intelligence_platform.gold.customer_metrics",
    "product_intelligence_platform.gold.customer_segments",
    "product_intelligence_platform.gold.customer_segment_profiles",
    # "product_intelligence_platform.gold.product_recommendations",
    "product_intelligence_platform.gold.daily_product_demand",
    "product_intelligence_platform.gold.demand_forecast_evaluation",
}

MAX_ROWS = 500

class SQLValidationError(ValueError):
    """Raised when generated SQL does not meet the query rules."""

def _get_table_name(table: exp.Table) -> str:
    """Return a fully qualified catalog.schema.table name."""

    if not isinstance(table.this, exp.Identifier):
        raise SQLValidationError("Table functions and dynamic table references are not allowed.")

    catalog = (table.catalog or "").lower()
    schema = (table.db or "").lower()
    name = (table.name or "").lower()

    if not catalog or not schema or not name:
        raise SQLValidationError(
            "Use fully qualified table names: catalog.schema.table."
        )

    return f"{catalog}.{schema}.{name}"

def validate_and_limit_sql(sql: str) -> str:
    """
    Validate a single read-only SQL query and enforce a maximum row limit.

    Returns the validated SQL in Databricks SQL dialect.
    """

    if not sql or not sql.strip():
        raise SQLValidationError("SQL query is empty.")

    try:
        statements = sqlglot.parse(sql, read="databricks")
    except sqlglot.errors.ParseError as exc:
        raise SQLValidationError("Generated SQL has invalid syntax.") from exc

    # Reject multiple statements and empty statements.
    if len(statements) != 1 or statements[0] is None:
        raise SQLValidationError("Only one SQL statement is allowed.")

    query = statements[0]

    # A SELECT, or a SELECT using CTEs, is accepted.
    # UNION / INTERSECT / EXCEPT are query expressions too.
    if not isinstance(query, exp.Query):
        raise SQLValidationError("Only read-only SELECT queries are allowed.")

    # Identify CTE names so they are not mistaken for physical tables.
    cte_names = {
        cte.alias_or_name.lower()
        for cte in query.find_all(exp.CTE)
        if cte.alias_or_name
    }

    # Check every physical table reference, including references inside CTEs.
    for table in query.find_all(exp.Table):
        if not table.db and not table.catalog and table.name.lower() in cte_names:
            continue

        full_name = _get_table_name(table)

        if full_name not in ALLOWED_TABLES:
            raise SQLValidationError(
                f"Access to table '{full_name}' is not allowed."
            )

    # Enforce the maximum number of returned rows.
    limit = query.args.get("limit")

    if limit is None:
        query.set(
            "limit",
            exp.Limit(expression=exp.Literal.number(MAX_ROWS))
        )
    else:
        limit_expression = limit.args.get("expression")

        if not isinstance(limit_expression, exp.Literal):
            raise SQLValidationError("LIMIT must be a numeric literal.")

        if limit_expression.is_string:
            raise SQLValidationError("LIMIT must be numeric.")

        try:
            requested_limit = int(limit_expression.this)
        except (TypeError, ValueError) as exc:
            raise SQLValidationError("LIMIT must be a valid integer.") from exc

        if requested_limit <= 0:
            raise SQLValidationError("LIMIT must be greater than zero.")

        if requested_limit > MAX_ROWS:
            limit.set("expression", exp.Literal.number(MAX_ROWS))

    return query.sql(dialect="databricks")