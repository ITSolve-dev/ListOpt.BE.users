from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.api.v1.schemas import User
from src.deps import SessionDep, TokenPayloadDep, TransactionDep
from src.enums import Country
from src.user_service import get_user_by, update_user

router = APIRouter(prefix="/users")


@router.get("/me")
async def me(session: SessionDep, payload: TokenPayloadDep) -> User:
    user = await get_user_by(session=session, id=payload.sub)
    if not user:
        raise HTTPException(status_code=404, detail="user.not_found")
    return User.model_validate(user)


class UserUpdateRequest(BaseModel):
    email: str | None = None
    telephone: str | None = None
    is_active: bool | None = None
    role_id: int | None = None
    country: Country | None = None
    first_name: str | None = None
    last_name: str | None = None
    position: str | None = None


@router.patch("/me")
async def update_me(
    tx: TransactionDep, payload: TokenPayloadDep, data: UserUpdateRequest
) -> User:
    user = await get_user_by(session=tx, id=payload.sub)
    if not user:
        raise HTTPException(status_code=404, detail="user.not_found")
    user = await update_user(
        session=tx, user=user, **data.model_dump(exclude_defaults=True)
    )
    return User.model_validate(user)
