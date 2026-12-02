from sqlalchemy.orm import Session

from hexacore.repository.base.read_query_executor import BaseReadQueryExecutor


class SQLAlchemyReadQueryExecutor[T](BaseReadQueryExecutor[T]):
    """Abstract base class for SQLAlchemy read query executors."""

    session: Session

    def __init__(self, session: Session) -> None:
        """Initialize the SQLAlchemy read query executor with a session.

        Args:
            session (Session): The SQLAlchemy session to use for executing read queries.
        """
        self.session = session
