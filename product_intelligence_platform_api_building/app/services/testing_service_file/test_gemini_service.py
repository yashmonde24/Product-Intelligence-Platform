# This test makes a real Gemini API request, 
# so it requires a valid API key, model name, and completed schema context.
from app.services.gemini_service import GeminiSQLService
from app.services.schema_context import SCHEMA_CONTEXT
from app.services.sql_validator import validate_and_limit_sql

service = GeminiSQLService()

question = """
Which 10 products have the highest number of transactions?
"""

# Step 1: Generate SQL
generated_sql = service.generate_sql(
    question=question,
    schema_context=SCHEMA_CONTEXT,
)

print("Generated SQL:")
print(generated_sql)

# Step 2: Validate the generated SQL
validated_sql = validate_and_limit_sql(generated_sql)

print("\nValidated SQL:")
print(validated_sql)