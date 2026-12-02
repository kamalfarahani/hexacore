from collections.abc import Callable

from sqlalchemy.orm import Session

from ..base_unit_of_work import BaseUnitOfWork

type SessionFactory = Callable[[], Session]


class SQLAlchemyUnitOfWork(BaseUnitOfWork):
    """Manage a SQLAlchemy session and its transaction.

    Accessing ``session`` or entering the context creates the session on demand.
    Call ``commit()`` explicitly to persist changes. After context exit, the
    instance can be used in a new context.
    """

    def __init__(
        self,
        session_factory: SessionFactory,
    ):
        """Configure the session factory for this unit of work.

        Args:
            session_factory: Factory that creates a session for this unit of work.
        """
        self._session_factory = session_factory
        self._session: Session | None = None

    @property
    def session(self) -> Session:
        """The session owned by this unit of work, created on first access."""
        if self._session is None:
            self._session = self._session_factory()

        return self._session

    def start(self) -> None:
        """Create the session if needed, reusing any existing session."""
        try:
            _ = self.session
        except BaseException:
            self.done()
            raise

    def done(self) -> None:
        """Roll back pending changes and close the session.

        Attempt to close the session even if rollback fails. Clear the cached
        session even if cleanup raises.
        Do nothing if no session exists.
        """
        try:
            try:
                self.rollback()
            finally:
                if self._session is not None:
                    self._session.close()
        finally:
            self._session = None

    def commit(self) -> None:
        """Flush pending changes and commit the current session's transaction.

        Do nothing if no session exists.
        """
        if self._session is not None:
            self._session.commit()

    def rollback(self) -> None:
        """Discard pending changes in the current session's transaction.

        Do nothing if no session exists.
        """
        if self._session is not None:
            self._session.rollback()
