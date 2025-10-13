import logging
from typing import Annotated, AsyncGenerator

from casbin import AsyncEnforcer
from casbin_async_sqlalchemy_adapter import Adapter
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from config import config
from jwt import (
    DecodeError,
    InvalidTokenError,
)
from src.db import Session
from src.jwt import TokenPayload, decode_token, verify_token

log = logging.getLogger(__name__)


async def get_session() -> AsyncGenerator[AsyncSession]:
    async with Session() as session:
        yield session


SessionDep = Annotated[AsyncSession, Depends(get_session)]


async def get_transaction() -> AsyncGenerator[AsyncSession]:
    async with Session.begin() as tx:
        yield tx


TransactionDep = Annotated[AsyncSession, Depends(get_transaction)]


async def get_adapter(session: SessionDep) -> Adapter:
    adapter = Adapter(
        config.DB_URL.unicode_string(),
        db_session=session,
    )
    return adapter


AdapterDep = Annotated[Adapter, Depends(get_adapter)]


async def get_enforcer(adapter: AdapterDep) -> AsyncEnforcer:
    enforcer = AsyncEnforcer("model.conf", adapter)
    await enforcer.load_policy()
    return enforcer


EnforcerDep = Annotated[AsyncEnforcer, Depends(get_enforcer)]

bearer = HTTPBearer()


def access_token(
    security: HTTPAuthorizationCredentials = Depends(bearer),
) -> str:
    try:
        return verify_token(security.credentials)
    except (InvalidTokenError, DecodeError) as e:
        raise HTTPException(
            status_code=401,
            detail=str(e).lower().replace(" ", "_").replace('"', ""),
        ) from e
    except ValidationError as e:
        log.warning(e)
        raise HTTPException(
            status_code=401, detail="invalid_token_payload"
        ) from e


def get_token_payload(
    token: str = Depends(access_token),
) -> TokenPayload:
    payload = decode_token(token)
    validated_payload = TokenPayload.model_validate(payload)
    return validated_payload


TokenPayloadDep = Annotated[TokenPayload, Depends(get_token_payload)]
