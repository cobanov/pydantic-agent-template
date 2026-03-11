from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

from app.config import settings

API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)


async def verify_api_key(api_key: str | None = Security(API_KEY_HEADER)) -> str:
    if not settings.app_api_key:
        if not settings.auth_disabled:
            raise HTTPException(
                status_code=500,
                detail="Server misconfiguration: set APP_API_KEY or AUTH_DISABLED=true",
            )
        return "no-auth"

    if api_key != settings.app_api_key:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")
    return api_key
