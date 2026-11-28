from api.schemas import ReadinessResponse
from persistence.database import UnitOfWork


def check_readiness(unit_of_work: UnitOfWork) -> ReadinessResponse:
    """Ready once the database answers. The database's own error says when it does not."""
    unit_of_work.ping()
    return ReadinessResponse(status="ready")
