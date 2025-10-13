from datetime import datetime, timedelta
from typing import Any

from pydantic import BaseModel

from config import config
from jwt import decode, encode


class TokenPayload(BaseModel):
    sub: int
    iss: str
    aud: list[str]
    exp: int | float


def decode_token(token: str) -> dict[str, Any]:
    payload: dict[str, Any] = decode(
        token,
        key=config.SIGNING_KEY,
        algorithms=["HS256"],
        options={"verify_signature": True},
        audience=config.AUDIENCE,
        issuer=config.ISSUER,
    )
    return payload


def verify_token(token: str) -> str:
    payload = decode_token(token)
    TokenPayload.model_validate(payload)
    return token


def encode_token(payload: dict[str, Any]) -> str:
    access_token = encode(payload, config.SIGNING_KEY, algorithm="HS256")
    return access_token


def generate_access_token(user_id: int) -> str:
    access_token = encode_token(
        {
            "sub": str(user_id),
            "iss": config.ISSUER,
            "aud": config.AUDIENCE,
            "exp": (
                datetime.now() + timedelta(minutes=config.ACCESS_LIFETIME)
            ).timestamp(),
        }
    )
    return access_token
