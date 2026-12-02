from abc import ABC, abstractmethod

from katharos.types import Result


class BaseWriteQueryExecutor[T](ABC):
    """Define how a repository write transaction is executed.

    Subclasses implement `execute` to perform the transaction and
    `expected_change` to report its anticipated effect. Calling an executor
    directly runs the transaction.
    """

    @abstractmethod
    def execute(self) -> Result[Exception, None]:
        """Execute the write transaction."""

    @abstractmethod
    def expected_change(self) -> T:
        """Return the change that executing the write transaction is expected to produce."""

    def __call__(self) -> Result[Exception, None]:
        """Call the execute method."""
        return self.execute()
