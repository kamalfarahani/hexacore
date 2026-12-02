from sqlalchemy.orm import Session

from hexacore.repository.base.write_query_executor import BaseWriteQueryExecutor


class SQLAlchemyWriteQueryExecutor[T, I](BaseWriteQueryExecutor[T, I]):
    """Abstract base class for SQLAlchemy write query executors."""

    session: Session

    def __init__(self, session: Session) -> None:
        """Initialize the SQLAlchemy write query executor with a session.

        Args:
            session: The SQLAlchemy session to use for executing write queries.
        """
        self.session = session
