from collections.abc import Iterator

import pytest
from sqlalchemy import Column, Integer, MetaData, Table, create_engine, select
from sqlalchemy.engine import Engine
from sqlalchemy.exc import InvalidRequestError
from sqlalchemy.orm import Session

from hexacore.unit_of_work.sqlalchemy import SQLAlchemyUnitOfWork

metadata = MetaData()
items = Table("items", metadata, Column("id", Integer, primary_key=True))


@pytest.fixture
def engine() -> Iterator[Engine]:
    engine = create_engine("sqlite:///:memory:")
    try:
        metadata.create_all(engine)
        yield engine
    finally:
        engine.dispose()


@pytest.mark.parametrize("action", ["commit", "rollback", "exit"])
def test_transaction_persistence(engine: Engine, action: str) -> None:
    uow = SQLAlchemyUnitOfWork(lambda: Session(engine))

    with uow as active:
        assert active is uow
        uow.session.execute(items.insert().values(id=1))
        if action == "commit":
            uow.commit()
        elif action == "rollback":
            uow.rollback()
            assert uow.session.scalars(select(items.c.id)).all() == []

    with engine.connect() as connection:
        assert connection.scalars(select(items.c.id)).all() == (
            [1] if action == "commit" else []
        )


def test_context_exception_rolls_back_and_releases_session(engine: Engine) -> None:
    session = Session(engine, close_resets_only=False)
    uow = SQLAlchemyUnitOfWork(lambda: session)
    error = ValueError("body failed")

    with pytest.raises(ValueError) as caught, uow:
        uow.session.execute(items.insert().values(id=1))
        raise error

    assert caught.value is error
    with pytest.raises(InvalidRequestError, match="permanently closed"):
        session.execute(select(items.c.id))
    with engine.connect() as connection:
        assert connection.scalars(select(items.c.id)).all() == []


def test_lazy_session_reused_on_entry_and_repeated_start(engine: Engine) -> None:
    sessions: list[Session] = []

    def create_session() -> Session:
        session = Session(engine)
        sessions.append(session)
        return session

    uow = SQLAlchemyUnitOfWork(create_session)
    uow.commit()
    uow.rollback()
    uow.done()
    assert sessions == []

    session = uow.session
    with uow:
        uow.start()
        assert uow.session is session
    uow.done()
    assert sessions == [session]


def test_failed_session_creation_allows_retry(engine: Engine) -> None:
    error = RuntimeError("session creation failed")
    session = Session(engine)
    outcomes = iter((error, session))

    def create_session() -> Session:
        outcome = next(outcomes)
        if isinstance(outcome, RuntimeError):
            raise outcome
        return outcome

    uow = SQLAlchemyUnitOfWork(create_session)
    with pytest.raises(RuntimeError) as caught, uow:
        pytest.fail("Context body ran after session creation failed")

    assert caught.value is error
    with uow:
        assert uow.session is session


@pytest.mark.parametrize("method", ["rollback", "close"])
def test_cleanup_failure_still_closes_session_and_allows_reuse(
    engine: Engine, method: str
) -> None:
    error = RuntimeError("cleanup failed")

    class FailingSession(Session):
        def rollback(self) -> None:
            if method == "rollback":
                raise error
            super().rollback()

        def close(self) -> None:
            super().close()
            if method == "close":
                raise error

    first = FailingSession(engine, close_resets_only=False)
    second = Session(engine)
    sessions = iter((first, second))
    uow = SQLAlchemyUnitOfWork(lambda: next(sessions))

    with pytest.raises(RuntimeError) as caught, uow:
        uow.session.execute(items.insert().values(id=1))

    assert caught.value is error
    with pytest.raises(InvalidRequestError, match="permanently closed"):
        first.execute(select(items.c.id))
    with uow:
        assert uow.session is second
        assert uow.session.scalars(select(items.c.id)).all() == []
