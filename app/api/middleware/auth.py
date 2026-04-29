from fastapi import Request, HTTPException, Security
from fastapi.security.api_key import APIKeyHeader
from app.core.config import settings

api_key_header = APIKeyHeader(name="X-API-KEY", auto_error=False)

async def verify_api_key(api_key: str = Security(api_key_header)):
    if not api_key:
        raise HTTPException(
            status_code=401, 
            detail={"success": False, "error_code": "FIN-401", "message": "API Key is missing"}
        )
    if api_key != settings.x_api_key:
        raise HTTPException(
            status_code=403, 
            detail={"success": False, "error_code": "FIN-403", "message": "Invalid API Key"}
        )
    return api_key
