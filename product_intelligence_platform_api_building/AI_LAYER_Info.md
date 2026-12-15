# Gemini sql generation
Here, We'll build this in separate files so the SQL security logic stays independent of Gemini.

The request flow will be:
1. User asks a business question in Streamlit.
2. Gemini converts the question into SQL using the Gold schema context.
3. A SQL validator checks the generated query.
4. Only a validated, read-only query reaches Databricks.
5. Gemini explains the returned data in plain language.
Here, We'll start with the SQL validator. 
This is the security gate: Gemini-generated SQL must be treated as untrusted input.

# Build the API endpoint that accepts a business question, generates SQL, validates it, executes it against Databricks, and returns the results.

Here, We'll keep the responsibilities separate:
- schemas/assistant.py validates the incoming request and outgoing response.
- routers/assistant.py coordinates the workflow.
- database.py executes the already-validated SQL.
- gemini_service.py generates SQL.
- sql_validator.py checks SQL before execution.
The API will return the generated SQL and a preview of the results, so users can inspect how the answer was produced.

# Build the Streamlit AI chat interface
Here, We'll connect the Streamlit frontend to the FastAPI assistant endpoint.

Users will be able to ask questions such as:
- Which products have the highest transaction volume?
- Which customer segment has the highest average spending?
- Show the top 10 recommended products for a customer.
- How does actual product demand compare with predicted demand?
The interface will display the answer, generated SQL, and query results. 
Here, We'll keep the Databricks and Gemini credentials entirely in the backend.