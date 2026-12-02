from collections.abc import Iterator

import pytest
from katharos.types import Result
from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from hexacore.repository import (
    SQLAlchemyReadQueryExecutor,
    SQLAlchemyWriteQueryExecutor,
)


class Base(DeclarativeBase):
    pass


class UserRow(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]


class ReadUserName(SQLAlchemyReadQueryExecutor[str | None]):
    def __init__(self, session: Session, user_id: int) -> None:
        super().__init__(session)
        self.user_id = user_id

    def execute(self) -> Result[Exception, str | None]:
        name = self.session.scalar(
            select(UserRow.name).where(UserRow.id == self.user_id)
        )
        return Result.Success(name)


class AddUser(SQLAlchemyWriteQueryExecutor[None, int]):
    def __init__(self, session: Session, name: str) -> None:
        super().__init__(session)
        self.user = UserRow(name=name)

    def execute(self) -> Result[Exception, None]:
        self.session.add(self.user)
        self.session.flush()
        return Result.Success(None)

    def intermediate_data(self) -> int:
        return self.user.id


@pytest.fixture
def session() -> Iterator[Session]:
    engine = create_engine("sqlite:///:memory:")
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as session:
            yield session
    finally:
        engine.dispose()


def test_sqlalchemy_read_uses_supplied_session(session: Session):
    session.add(UserRow(id=1, name="Alice"))
    session.flush()
    executor = ReadUserName(session, user_id=1)

    assert executor.session is session
    result = executor()
    assert result.is_success()
    assert result.value == "Alice"


def test_sqlalchemy_write_returns_generated_id_and_can_be_rolled_back(session: Session):
    executor = AddUser(session, name="Alice")
    users = select(UserRow.id, UserRow.name)

    assert executor.session is session
    assert not session.new
    assert session.execute(users).all() == []

    result = executor()
    assert result.is_success()
    assert result.value is None
    generated_id = executor.intermediate_data()
    assert isinstance(generated_id, int)
    assert session.execute(users).all() == [(generated_id, "Alice")]

    session.rollback()
    assert session.execute(users).all() == []
