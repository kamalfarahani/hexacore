"""Abstract unit-of-work interface."""

from abc import ABC, abstractmethod
from types import TracebackType
from typing import Self


class BaseUnitOfWork(ABC):
    """Manage a transaction and its resources within a context.

    Call ``commit()`` explicitly to persist changes. Both normal and
    exceptional context exit invoke ``done()`` for cleanup.
    """

    def __enter__(self) -> Self:
        """Enter the unit of work context manager.

        Returns:
            This unit of work instance.
        """
        self.start()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Exit the unit of work context manager."""
        self.done()

    @abstractmethod
    def start(self) -> None:
        """Prepare the unit of work for use."""
        raise NotImplementedError()

    @abstractmethod
    def done(self) -> None:
        """Roll back any uncommitted changes before releasing resources."""
        raise NotImplementedError()

    @abstractmethod
    def commit(self) -> None:
        """Flush all pending changes and commit the current transaction."""
        raise NotImplementedError()

    @abstractmethod
    def rollback(self) -> None:
        """Discard all pending changes by rolling back the current transaction."""
        raise NotImplementedError()
