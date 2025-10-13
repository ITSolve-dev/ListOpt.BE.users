from typing import NotRequired, TypedDict, Unpack

from sqlalchemy import insert, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from src.db.tables import User, UserRole
from src.enums import Country


class GetUserRequest(TypedDict):
    id: NotRequired[int]
    email: NotRequired[str]


async def get_user_by(
    session: AsyncSession, **kwargs: Unpack[GetUserRequest]
) -> User | None:
    stmt = select(User).filter_by(**kwargs)
    user = await session.scalar(stmt)
    return user


class CreateUserRequest(TypedDict):
    email: str
    password: str


async def create_user(
    session: AsyncSession, **kwargs: Unpack[CreateUserRequest]
) -> User | None:
    stmt = insert(User).values(**kwargs).returning(User)
    user = await session.scalar(stmt)
    await session.flush()
    await session.refresh(user)
    return user


class UpdateUserRequest(TypedDict):
    email: NotRequired[str]
    telephone: NotRequired[str]
    is_active: NotRequired[bool]
    role_id: NotRequired[int]
    country: NotRequired[Country]
    first_name: NotRequired[str]
    last_name: NotRequired[str]
    position: NotRequired[str]


async def update_user(
    session: AsyncSession, user: User, **kwargs: Unpack[UpdateUserRequest]
) -> User:
    stmt = update(User).where(User.id == user.id).values(**kwargs)
    await session.execute(stmt)
    await session.flush()
    await session.refresh(user)
    return user


class UserRoleRequest(GetUserRequest): ...


async def get_user_role(
    session: AsyncSession, **kwargs: Unpack[UserRoleRequest]
) -> UserRole | None:
    stmt = select(User).filter_by(**kwargs).options(joinedload(User.role))
    user = await session.scalar(stmt)
    if not user:
        return None
    return user.role
