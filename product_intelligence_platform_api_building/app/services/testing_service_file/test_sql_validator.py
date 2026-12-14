from app.services.sql_validator import (
    validate_and_limit_sql,
    SQLValidationError,
)

valid_query = """
SELECT article_id, COUNT(*) AS transaction_count
FROM product_intelligence_platform.gold.fact_transactions
GROUP BY article_id
"""

print("VALID QUERY:")
print(validate_and_limit_sql(valid_query))

invalid_query = """
DELETE FROM product_intelligence_platform.gold.fact_transactions
"""

print("\nINVALID QUERY:")

try:
    validate_and_limit_sql(invalid_query)
except SQLValidationError as error:
    print(f"Blocked: {error}")

unauthorized_query = """
SELECT *
FROM product_intelligence_platform.bronze.transactions_raw
"""

print("\nUNAUTHORIZED TABLE:")

try:
    validate_and_limit_sql(unauthorized_query)
except SQLValidationError as error:
    print(f"Blocked: {error}")