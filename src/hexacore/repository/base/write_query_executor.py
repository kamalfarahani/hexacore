from abc import ABC, abstractmethod

from katharos.types import Result


class BaseWriteQueryExecutor[T, I](ABC):
    @abstractmethod
    def execute(self) -> Result[Exception, None]:
        """Execute the write transaction."""

    @abstractmethod
    def intermediate_data(self) -> I:
        """Return the intermediate data produced by the write transaction such as generated IDs or computed values."""

    def __call__(self) -> Result[Exception, None]:
        """Call the execute method."""
        return self.execute()
