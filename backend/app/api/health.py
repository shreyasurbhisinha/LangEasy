from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core.database import check_database_connection

router = APIRouter()


@router.get("/health")
def health() -> JSONResponse:
    database_ok = check_database_connection()
    payload = {"status": "ok" if database_ok else "degraded"}
    return JSONResponse(status_code=200 if database_ok else 503, content=payload)
