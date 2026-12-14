# This contains reusable authentication dependency. 
# It checks the X-API-Key header on incoming requests.

import secrets

from fastapi import Header, HTTPException, status
from app.config import settings

# def verify_api_key(x_api_key: str = Header(..., alias="X-API-Key"),):
#     """Verify the API key supplied by the frontend."""
#     # Performs a timing-resistant comparison. The API key is never returned in an error message.
#     if not secrets.compare_digest(x_api_key, settings.api_secret_key,):
#         raise HTTPException(
#             status_code=status.HTTP_401_UNAUTHORIZED,
#             detail="Invalid or missing API key.",
#         )

#     return True

def verify_api_key(x_api_key: str | None = Header(default=None, alias="X-API-Key",),):
    if not x_api_key or not secrets.compare_digest(
        x_api_key,
        settings.api_secret_key,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key.",
        )

    return True