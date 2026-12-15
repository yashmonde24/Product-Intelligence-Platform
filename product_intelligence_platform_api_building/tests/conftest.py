

# This file will provide reusable fixtures for API tests.
# Here, We'll replace the Gemini and Databricks operations with mock functions, 
# so tests don't incur API costs or require a live warehouse.
# This fixture bypasses authentication only inside the test client. 
# It does not change running application's authentication settings.
import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.security import verify_api_key

@pytest.fixture
def client():
    app.dependency_overrides[verify_api_key] = lambda: True

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()

# @pytest.fixture
# def client():
#     app.dependency_overrides[verify_api_key] = lambda: True
#     try:
#         with TestClient(app) as test_client:
#             yield test_client
#     finally:
#         app.dependency_overrides.clear()