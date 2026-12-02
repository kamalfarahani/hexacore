from sqlalchemy.orm import Session

from hexacore.repository.base.write_query_executor import BaseWriteQueryExecutor


class SQLAlchemyWriteQueryExecutor[T](BaseWriteQueryExecutor[T]):
    """Abstract base class for SQLAlchemy write query executors."""

    session: Session

    def __init__(self, session: Session) -> None:
        """Initialize the SQLAlchemy write query executor with a session.

        Args:
            session (Session): The SQLAlchemy session to use for executing write queries.
        """
        self.session = session
