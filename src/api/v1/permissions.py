from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from src.deps import EnforcerDep, SessionDep, TokenPayloadDep
from src.user_service import get_user_role

router = APIRouter(prefix="/permissions")


class CheckPermissionResponse(BaseModel):
    ok: bool


@router.get("/check")
async def check_permissions(
    enforcer: EnforcerDep,
    payload: TokenPayloadDep,
    session: SessionDep,
    resource: str = Query(
        ...,
        description="Resource",
        title="Resource",
        alias="r",
        serialization_alias="resource",
        validation_alias="resource",
    ),
    action: str = Query(
        ...,
        description="Action",
        title="Action",
        alias="a",
        serialization_alias="action",
        validation_alias="action",
    ),
) -> CheckPermissionResponse:
    role = await get_user_role(session=session, id=payload.sub)
    if not role:
        raise HTTPException(status_code=404, detail="role.not_found")
    return CheckPermissionResponse(
        ok=enforcer.enforce(role.name, resource, action)
    )
