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


class AddUser(SQLAlchemyWriteQueryExecutor[tuple[int, str]]):
    def __init__(self, session: Session, user_id: int, name: str) -> None:
        super().__init__(session)
        self.user_id = user_id
        self.name = name

    def execute(self) -> Result[Exception, None]:
        self.session.add(UserRow(id=self.user_id, name=self.name))
        return Result.Success(None)

    def expected_change(self) -> tuple[int, str]:
        return self.user_id, self.name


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


def test_sqlalchemy_write_can_be_previewed_and_rolled_back(session: Session):
    executor = AddUser(session, user_id=1, name="Alice")
    user_names = select(UserRow.name)

    assert executor.session is session
    assert executor.expected_change() == (1, "Alice")
    assert not session.new
    assert session.scalars(user_names).all() == []

    result = executor()
    assert result.is_success()
    assert result.value is None
    session.flush()
    assert session.scalars(user_names).all() == ["Alice"]

    session.rollback()
    assert session.scalars(user_names).all() == []
