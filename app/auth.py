import os

from fastapi import Header, HTTPException


def require_token(x_api_token: str = Header(default="")):
    if x_api_token != os.getenv("ORDERDESK_TOKEN", "test-token"):
        raise HTTPException(status_code=401, detail="Invalid token")
