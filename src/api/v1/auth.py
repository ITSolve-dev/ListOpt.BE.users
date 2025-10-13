import logging

from fastapi import APIRouter, HTTPException, Query
from passlib.context import CryptContext
from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

from src.api.v1.schemas import User
from src.api.v1.schemas.company import Company
from src.company_service import create_company
from src.deps import SessionDep, TransactionDep
from src.enums import CompanyStatus
from src.jwt import generate_access_token
from src.token_service import (
    create_refresh_token,
    delete_refresh_token,
    get_refresh_token,
)
from src.user_service import create_user, get_user_by

log = logging.getLogger(__name__)

router = APIRouter(prefix="/auth")

crypt_context = CryptContext(schemes=["sha256_crypt"])


class LoginRequest(BaseModel):
    email: str
    password: str


class JWTTokens(BaseModel):
    model_config = ConfigDict(populate_by_name=True, alias_generator=to_camel)
    access_token: str
    refresh_token: str


@router.post("/login")
async def login(request: LoginRequest, session: SessionDep) -> JWTTokens:
    user = await get_user_by(session, email=request.email)
    if not user:
        raise HTTPException(status_code=404, detail="users.not_found")

    is_equal = crypt_context.verify(request.password, user.password)
    if not is_equal:
        raise HTTPException(status_code=401, detail="auth.invalid_password")
    access_token = generate_access_token(user.id)
    refresh_token = crypt_context.hash(access_token)
    await delete_refresh_token(session=session, user_id=user.id)
    await create_refresh_token(
        session=session, user_id=user.id, token=refresh_token
    )
    log.info(f"User {user.id} logged in")
    return JWTTokens(access_token=access_token, refresh_token=refresh_token)


class SignupRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True, alias_generator=to_camel)
    email: str
    password: str
    telephone: str
    role_id: int
    country: str
    first_name: str
    last_name: str
    position: str
    company_name: str


class SignupResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True, alias_generator=to_camel)
    user: User
    company: Company


class CompanyCreateError(HTTPException):
    def __init__(self) -> None:
        super().__init__(status_code=400, detail="companies.create_failed")


class UserCreateError(HTTPException):
    def __init__(self) -> None:
        super().__init__(status_code=400, detail="users.create_failed")


@router.post("/signup")
async def signup(request: SignupRequest, tx: TransactionDep) -> SignupResponse:
    password_hash = crypt_context.hash(request.password)
    try:
        user = await create_user(
            tx,
            **request.model_dump(exclude={"password", "company_name"}),
            password=password_hash,
        )
    except Exception as e:
        raise UserCreateError from e
    if not user:
        raise UserCreateError
    try:
        company = await create_company(
            tx,
            user_id=user.id,
            name=request.company_name,
            status=CompanyStatus.NOT_VERIFIED,
        )
    except Exception as e:
        raise CompanyCreateError from e
    if not company:
        raise CompanyCreateError
    return SignupResponse.model_validate(
        {
            "user": User.model_validate(user),
            "company": Company.model_validate(company),
        }
    )


@router.post("/refresh")
async def refresh_token(
    session: SessionDep, token: str = Query(...)
) -> JWTTokens:
    refresh_token = await get_refresh_token(session=session, token=token)
    if not refresh_token:
        raise HTTPException(status_code=404, detail="refresh_token.not_found")
    user_id = refresh_token.user_id
    access_token = generate_access_token(user_id=user_id)
    refresh_token = crypt_context.hash(access_token)
    await delete_refresh_token(session=session, user_id=user_id)
    await create_refresh_token(
        session=session, user_id=user_id, token=refresh_token
    )
    return JWTTokens(access_token=access_token, refresh_token=refresh_token)
