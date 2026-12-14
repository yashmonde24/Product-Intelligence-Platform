# Here, we'll test the complete API route with mocked services.

from unittest.mock import patch
from app.routers import assistant
from tests.test_conf import client

def test_assistant_successful_request(client):

    fake_sql = """
        SELECT article_id, COUNT(*) AS transaction_count
        FROM product_intelligence_platform.gold.fact_transactions
        GROUP BY article_id
        LIMIT 500
    """

    fake_rows = [
        {
            "article_id": "100001",
            "transaction_count": 120,
        },
        {
            "article_id": "100002",
            "transaction_count": 95,
        },
    ]

    with (
        patch.object(
            assistant.gemini_service,
            "generate_sql",
            return_value=fake_sql,
        ) as mock_sql,
        patch.object(
            assistant,
            "fetch_all",
            return_value=fake_rows,
        ) as mock_database,
        patch.object(
            assistant.gemini_service,
            "generate_business_explanation",
            return_value="Product 100001 has the highest transaction count.",
        ) as mock_explanation,
    ):

        response = client.post(
            "/api/v1/assistant/ask",
            json={
                "question": "Which products have the highest transaction count?",
                "history": [],
            },
        )

    assert response.status_code == 200

    data = response.json()

    assert data["question"] == (
        "Which products have the highest transaction count?"
    )
    assert data["answer"].startswith("Product 100001")
    assert data["row_count"] == 2
    assert len(data["rows"]) == 2

    mock_sql.assert_called_once()
    mock_database.assert_called_once()
    mock_explanation.assert_called_once()

def test_assistant_rejects_unauthorized_table(client):

    unsafe_sql = """
        SELECT *
        FROM product_intelligence_platform.bronze.transactions_raw
    """

    with (
        patch.object(
            assistant.gemini_service,
            "generate_sql",
            return_value=unsafe_sql,
        ),
        patch.object(assistant, "fetch_all") as mock_database,
    ):

        response = client.post(
            "/api/v1/assistant/ask",
            json={
                "question": "Show raw transaction records.",
                "history": [],
            },
        )

    assert response.status_code == 400
    mock_database.assert_not_called()

def test_assistant_rejects_invalid_request(client):

    response = client.post(
        "/api/v1/assistant/ask",
        json={
            "question": "Hi",
            "history": [],
        },
    )

    assert response.status_code == 422

def test_assistant_handles_empty_results(client):

    with (
        patch.object(
            assistant.gemini_service,
            "generate_sql",
            return_value=(
                "SELECT article_id FROM product_intelligence_platform.gold.dim_product LIMIT 500"
            ),
        ),
        patch.object(
            assistant,
            "fetch_all",
            return_value=[],
        ),
        patch.object(
            assistant.gemini_service,
            "generate_business_explanation",
            return_value=(
                "The query completed successfully, "
                "but no matching records were found."
            ),
        ),
    ):

        response = client.post(
            "/api/v1/assistant/ask",
            json={
                "question": "Find products matching this condition.",
                "history": [],
            },
        )

    assert response.status_code == 200
    assert response.json()["rows"] == []
    assert response.json()["row_count"] == 0