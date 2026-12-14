import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()



def get_setting(name: str, default: str = "") -> str:
    value = os.getenv(name)

    if value:
        return value

    try:
        return str(st.secrets.get(name, default))
    except (FileNotFoundError, AttributeError):
        return default

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000/api/v1"
)

API_TIMEOUT = int(
    os.getenv("API_TIMEOUT", "30")
)

API_SECRET_KEY = os.getenv("API_SECRET_KEY")

if not API_SECRET_KEY:
    raise RuntimeError(
        "API_SECRET_KEY is missing from frontend environment."
    )