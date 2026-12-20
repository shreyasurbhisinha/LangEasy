from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.auth import get_current_user_id
from app.core.database import get_db
from app.schemas.common import SuccessResponse
from app.schemas.dashboard import DashboardResponse
from app.services.dashboard_service import DashboardService

router = APIRouter(prefix="/api/v1/dashboard", tags=["dashboard"])


def get_dashboard_service(session: Annotated[Session, Depends(get_db)]) -> DashboardService:
    return DashboardService(session)


@router.get("", response_model=SuccessResponse[DashboardResponse])
def read_dashboard(
    user_id: Annotated[UUID, Depends(get_current_user_id)],
    service: Annotated[DashboardService, Depends(get_dashboard_service)],
) -> SuccessResponse[DashboardResponse]:
    return SuccessResponse(data=service.get_dashboard(user_id))
