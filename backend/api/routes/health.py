from fastapi import APIRouter

from api.controllers import check_readiness
from api.dependencies import UnitOfWorkDependency
from api.schemas import HealthResponse, ReadinessResponse

router = APIRouter()


@router.get("/health")
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.get("/ready")
def ready(unit_of_work: UnitOfWorkDependency) -> ReadinessResponse:
    return check_readiness(unit_of_work)
