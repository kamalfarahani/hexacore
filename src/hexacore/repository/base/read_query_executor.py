from abc import ABC, abstractmethod

from katharos.types import Result


class BaseReadQueryExecutor[T](ABC):
    """Define how a repository read query is executed.

    Subclasses implement `execute`. Calling an executor directly runs the same
    query and returns its result.
    """

    @abstractmethod
    def execute(self) -> Result[Exception, T]:
        """Execute the read query and return the result."""

    def __call__(self) -> Result[Exception, T]:
        """Execute the query by delegating to `execute`."""
        return self.execute()
