from sqlalchemy import delete, insert, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.tables import RefreshToken


async def create_refresh_token(
    *, session: AsyncSession, user_id: int, token: str
) -> RefreshToken | None:
    stmt = (
        insert(RefreshToken)
        .values(user_id=user_id, token=token)
        .returning(RefreshToken)
    )
    result = await session.scalar(stmt)
    await session.commit()
    return result


async def get_refresh_token(
    *, session: AsyncSession, token: str
) -> RefreshToken | None:
    stmt = select(RefreshToken).where(RefreshToken.token == token)
    result = await session.scalar(stmt)
    return result


async def delete_refresh_token(*, session: AsyncSession, user_id: int) -> None:
    stmt = delete(RefreshToken).where(RefreshToken.user_id == user_id)
    await session.execute(stmt)
    await session.commit()
