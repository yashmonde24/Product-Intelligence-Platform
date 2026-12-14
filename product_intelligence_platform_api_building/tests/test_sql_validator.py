# Here, We'll test valid queries, unauthorized tables, write operations, multiple statements, and row limits.

import pytest

from app.services.sql_validator import (
    validate_and_limit_sql,
    SQLValidationError,
)


# Valid SQL tests
def test_valid_select_query():
    query = """
        SELECT article_id, COUNT(*) AS transaction_count
        FROM product_intelligence_platform.gold.fact_transactions
        GROUP BY article_id
    """

    result = validate_and_limit_sql(query)

    assert "SELECT" in result.upper()
    assert "LIMIT 500" in result.upper()

def test_valid_query_with_existing_limit():
    query = """
        SELECT article_id
        FROM product_intelligence_platform.gold.dim_product
        LIMIT 10
    """

    result = validate_and_limit_sql(query)

    assert "LIMIT 10" in result.upper()

def test_limit_above_maximum_is_reduced():
    query = """
        SELECT article_id
        FROM product_intelligence_platform.gold.dim_product
        LIMIT 1000
    """

    result = validate_and_limit_sql(query)

    assert "LIMIT 500" in result.upper()

def test_valid_cte_query():
    query = """
        WITH product_counts AS (
            SELECT article_id, COUNT(*) AS total
            FROM product_intelligence_platform.gold.fact_transactions
            GROUP BY article_id
        )
        SELECT article_id, total
        FROM product_counts
    """

    result = validate_and_limit_sql(query)

    assert "WITH" in result.upper()
    assert "LIMIT 500" in result.upper()


# Invalid SQL tests
@pytest.mark.parametrize(
    "query",
    [
        "DELETE FROM product_intelligence_platform.gold.fact_transactions",
        "UPDATE product_intelligence_platform.gold.fact_transactions SET price = 0",
        "DROP TABLE product_intelligence_platform.gold.fact_transactions",
        "CREATE TABLE product_intelligence_platform.gold.test_table (id INT)",
        "INSERT INTO product_intelligence_platform.gold.fact_transactions VALUES (1)",
        "TRUNCATE TABLE product_intelligence_platform.gold.fact_transactions",
    ],
)
def test_write_queries_are_rejected(query):
    with pytest.raises(SQLValidationError):
        validate_and_limit_sql(query)

def test_unauthorized_table_is_rejected():
    query = """
        SELECT *
        FROM product_intelligence_platform.bronze.transactions_raw
    """

    with pytest.raises(SQLValidationError):
        validate_and_limit_sql(query)

def test_unauthorized_table_inside_cte_is_rejected():
    query = """
        WITH raw_data AS (
            SELECT *
            FROM product_intelligence_platform.bronze.transactions_raw
        )
        SELECT *
        FROM raw_data
    """

    with pytest.raises(SQLValidationError):
        validate_and_limit_sql(query)

def test_multiple_statements_are_rejected():
    query = """
        SELECT * FROM product_intelligence_platform.gold.dim_product;
        DELETE FROM product_intelligence_platform.gold.fact_transactions;
    """

    with pytest.raises(SQLValidationError):
        validate_and_limit_sql(query)

@pytest.mark.parametrize(
    "query",
    [
        "",
        "   ",
        "SELECT * FROM",
        "SELECT * FROM product_intelligence_platform.gold.dim_product LIMIT 0",
        "SELECT * FROM product_intelligence_platform.gold.dim_product LIMIT -1",
        "SELECT * FROM product_intelligence_platform.gold.dim_product LIMIT 'ten'",
    ],
)
def test_invalid_queries_are_rejected(query):
    with pytest.raises(SQLValidationError):
        validate_and_limit_sql(query)

def test_unqualified_table_is_rejected():
    query = """
        SELECT *
        FROM fact_transactions
    """

    with pytest.raises(SQLValidationError):
        validate_and_limit_sql(query)

def test_table_function_is_rejected():
    query = """
        SELECT *
        FROM read_files('/tmp/data.csv')
    """

    with pytest.raises(SQLValidationError):
        validate_and_limit_sql(query)

def test_empty_query_is_rejected():
    with pytest.raises(SQLValidationError):
        validate_and_limit_sql("")