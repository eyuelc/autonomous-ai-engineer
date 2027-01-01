from fastapi import Depends, HTTPException, status, Header
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY_HEADER_NAME = "Authorization"
EXPECTED_API_KEY = os.getenv("API_KEY")

if not EXPECTED_API_KEY:
    raise RuntimeError("API_KEY environment variable not set")

def get_api_key(
    api_key: Optional[str] = Header(None, alias=API_KEY_HEADER_NAME)
) -> str:
    """
    Dependency that verifies the presence and validity of an API key
    passed in the Authorization header. Raises HTTP 401 if the key
    is missing or incorrect.
    """
    if api_key is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API key in Authorization header",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if api_key != EXPECTED_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return api_key

# The returned value can be used by route handlers to confirm authentication
# and, if desired, to record the key usage or associate it with a user.
# Example usage in a route:
#
# @app.post("/add")
# async def add(..., api_key: str = Depends(get_api_key)):
#     ...
#
# This ensures that all protected endpoints enforce API key validation.