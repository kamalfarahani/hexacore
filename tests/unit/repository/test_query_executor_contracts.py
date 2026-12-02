from inspect import isabstract

import pytest
from katharos.types import Result

from hexacore.repository import (
    BaseReadQueryExecutor,
    BaseWriteQueryExecutor,
    SQLAlchemyReadQueryExecutor,
    SQLAlchemyWriteQueryExecutor,
)


class FixedRead(BaseReadQueryExecutor[str]):
    def __init__(self, result: Result[Exception, str]) -> None:
        self.result = result
        self.calls = 0

    def execute(self) -> Result[Exception, str]:
        self.calls += 1
        return self.result


class FixedWrite(BaseWriteQueryExecutor[None, str]):
    def __init__(self, result: Result[Exception, None]) -> None:
        self.result = result
        self.calls = 0

    def execute(self) -> Result[Exception, None]:
        self.calls += 1
        return self.result

    def intermediate_data(self) -> str:
        return "Alice"


@pytest.mark.parametrize(
    "executor_class, result",
    [
        pytest.param(FixedRead, Result.Success("Alice"), id="read-success"),
        pytest.param(
            FixedRead, Result.Failure(ValueError("read failed")), id="read-failure"
        ),
        pytest.param(FixedWrite, Result.Success(None), id="write-success"),
        pytest.param(
            FixedWrite, Result.Failure(ValueError("write failed")), id="write-failure"
        ),
    ],
)
def test_call_returns_execute_result(executor_class, result):
    executor = executor_class(result)

    assert executor() is result
    assert executor.calls == 1


@pytest.mark.parametrize(
    "executor_class",
    [
        BaseReadQueryExecutor,
        BaseWriteQueryExecutor,
        SQLAlchemyReadQueryExecutor,
        SQLAlchemyWriteQueryExecutor,
    ],
)
def test_executor_classes_are_abstract(executor_class):
    assert isabstract(executor_class)


@pytest.mark.parametrize(
    "executor_class", [BaseWriteQueryExecutor, SQLAlchemyWriteQueryExecutor]
)
def test_write_executors_require_execute_and_intermediate_data(executor_class):
    class ExecuteOnly(executor_class):
        def execute(self) -> Result[Exception, None]:
            return Result.Success(None)

    class IntermediateDataOnly(executor_class):
        def intermediate_data(self) -> str:
            return "Alice"

    assert isabstract(ExecuteOnly)
    assert isabstract(IntermediateDataOnly)
