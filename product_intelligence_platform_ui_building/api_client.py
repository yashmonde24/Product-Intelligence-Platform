# # Reusable API endpoints
# # All HTTP calls will go through this file. 
# # This avoids repeating request logic across dashboard pages.
# # Streamlit reruns the page when users interact with controls. 
# # We can cache successful API responses briefly to reduce repeated requests.
# import requests
# import streamlit as st

# from config import API_BASE_URL, API_TIMEOUT

# class APIClient:
#     # Client for communicating with the Product Intelligence API.
#     def __init__(self):
#         self.base_url = API_BASE_URL.rstrip("/")
#         self.timeout = API_TIMEOUT
#         self.session = requests.Session()

#     def _get(self, endpoint, params=None): # Protected

#         url = f"{self.base_url}/{endpoint.lstrip('/')}"

#         try:
#             response = requests.get(
#                 url,
#                 params=params,
#                 timeout=API_TIMEOUT
#             )

#             response.raise_for_status()

#             return response.json()

#         except requests.exceptions.Timeout:
#             raise RuntimeError("API request timed out.")

#         except requests.exceptions.ConnectionError:
#             raise RuntimeError("Unable to connect to FastAPI.")

#         except requests.exceptions.HTTPError as exc:
#             try:
#                 detail = response.json().get("detail", str(exc))
#             except ValueError:
#                 detail = str(exc)

#             raise RuntimeError(f"API error: {detail}")

#     def _post(self, endpoint: str, payload: dict):
#         url = f"{self.base_url}/{endpoint.lstrip('/')}"

#         response = self.session.post(
#             url,
#             json=payload,
#             timeout=self.timeout,
#         )

#         response.raise_for_status()
#         return response.json()

#     def get_health(self):

#         url = self.base_url.replace("/api/v1", "/health")

#         try:
#             response = requests.get(
#                 url,
#                 timeout=API_TIMEOUT
#             )

#             response.raise_for_status()
#             return response.json()

#         except requests.RequestException as exc:
#             raise RuntimeError(f"API health check failed: {exc}")

#     def get_customer_segment(self, customer_id):

#         return self._get(
#             f"customers/{customer_id}/segment"
#         )

#     def get_recommendations(self, customer_id, limit=10):

#         return self._get(
#             f"recommendations/{customer_id}",
#             params={"limit": limit}
#         )

#     def get_demand_evaluation(self, article_id, limit=28):

#         return self._get(
#             f"forecasting/products/{article_id}/evaluation",
#             params={"limit": limit}
#         )

#     def ask_assistant(self, question: str):
#         # Send a natural-language question to the AI assistant.

#         return self._post(
#             "assistant/ask",
#             {
#                 "question": question,
#             },
#         )

#     # @st.cache_data(ttl=60, show_spinner=False)
#     # def load_recommendations(customer_id, limit):

#     #     return api.get_recommendations(
#     #         customer_id,
#     #         limit
#     #     )
# # API object creation
# api = APIClient()

# NEw 
# Reusable API endpoints
# All HTTP calls will go through this file.
# This avoids repeating request logic across dashboard pages.
# Streamlit reruns the page when users interact with controls.
# We can cache successful API responses briefly to reduce repeated requests.
import requests

from config import API_BASE_URL, API_TIMEOUT, API_SECRET_KEY


class APIClient:
    """Client for communicating with the Product Intelligence API."""

    def __init__(self):
        self.base_url = API_BASE_URL.rstrip("/")
        self.timeout = API_TIMEOUT
        self.session = requests.Session()
        self.session.headers.update(
            {
                "X-API-Key": API_SECRET_KEY,
            }
        )

    def _request(self, method: str, url: str, *, params=None, payload=None):
        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                json=payload,
                timeout=self.timeout,
            )
            response.raise_for_status()
            return response.json()

        except requests.exceptions.Timeout:
            raise RuntimeError("API request timed out. Try a simpler question.")

        except requests.exceptions.ConnectionError:
            raise RuntimeError("Unable to connect to FastAPI.")

        except requests.exceptions.HTTPError as exc:
            try:
                detail = response.json().get("detail", str(exc))
            except ValueError:
                detail = str(exc)
            raise RuntimeError(f"API error: {detail}")

        except requests.exceptions.RequestException as exc:
            raise RuntimeError(f"API request failed: {exc}")

    def _get(self, endpoint: str, params=None):
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        return self._request("GET", url, params=params)

    def _post(self, endpoint: str, payload: dict):
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        return self._request("POST", url, payload=payload)

    def get_health(self):
        health_url = self.base_url.replace("/api/v1", "/health")
        return self._request("GET", health_url)

    def get_customer_segment(self, customer_id):
        return self._get(f"customers/{customer_id}/segment")

    def get_recommendations(self, customer_id, limit=10):
        return self._get(f"recommendations/{customer_id}", params={"limit": limit})

    def get_demand_evaluation(self, article_id, limit=28):
        return self._get(
            f"forecasting/products/{article_id}/evaluation",
            params={"limit": limit},
        )

    def ask_assistant(self, question: str, history: list[dict] | None = None,):
        """Send a natural-language question to the AI assistant."""
        return self._post("assistant/ask", {"question": question, "history": history or [],})


# API object creation
api = APIClient()