from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from persistence.database.errors import DatabaseUnavailableError
from persistence.database.repositories import (
    ChallengeRepository,
    CredentialRepository,
    EventRepository,
    LearnerRepository,
    LoginSessionRepository,
    ProblemReportRepository,
    RecoveryCodeRepository,
    SelectionRepository,
    UserRepository,
    UserSettingsRepository,
)


class UnitOfWork:
    """The repositories for one transaction, which only ``commit`` makes permanent.

    The session belongs to the caller, who closes it. Anything not committed is
    rolled back when it is closed.
    """

    def __init__(self, session: Session) -> None:
        self._session = session
        self.users = UserRepository(session)
        self.credentials = CredentialRepository(session)
        self.login_sessions = LoginSessionRepository(session)
        self.challenges = ChallengeRepository(session)
        self.recovery_codes = RecoveryCodeRepository(session)
        self.user_settings = UserSettingsRepository(session)
        self.problem_reports = ProblemReportRepository(session)
        self.learners = LearnerRepository(session)
        self.selections = SelectionRepository(session)
        self.events = EventRepository(session)

    def ping(self) -> None:
        """Check that the database answers, raising ``DatabaseUnavailableError`` if not."""
        try:
            self._session.execute(text("SELECT 1"))
        except SQLAlchemyError as error:
            raise DatabaseUnavailableError("The database is unavailable") from error

    def commit(self) -> None:
        self._session.commit()
