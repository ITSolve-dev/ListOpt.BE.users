from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.api.v1.schemas.company import Company
from src.company_service import get_company_by, update_company
from src.deps import SessionDep, TokenPayloadDep, TransactionDep
from src.enums import CompanyStatus, Taxation

router = APIRouter(prefix="/companies")


@router.get("/me")
async def get(payload: TokenPayloadDep, session: SessionDep) -> Company:
    company = await get_company_by(session=session, user_id=payload.sub)
    if not company:
        raise HTTPException(status_code=404, detail="company.not_found")
    return Company.model_validate(company)


class CompanyUpdateRequest(BaseModel):
    name: str | None = None
    status: CompanyStatus | None = None
    taxation: Taxation | None = None
    min_order: int | None = None
    terms: str | None = None
    photo: str | None = None
    description: str | None = None


@router.patch("/me")
async def update(
    payload: TokenPayloadDep, tx: TransactionDep, data: CompanyUpdateRequest
) -> Company:
    company = await get_company_by(tx, user_id=payload.sub)
    if not company:
        raise HTTPException(status_code=404, detail="company.not_found")
    company = await update_company(
        tx, company=company, **data.model_dump(exclude_defaults=True)
    )
    try:
        company = await update_company(
            tx, company=company, **data.model_dump(exclude_defaults=True)
        )
        return Company.model_validate(company)
    except Exception as e:
        raise HTTPException(
            status_code=400, detail="company.update_failed"
        ) from e
