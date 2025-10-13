from typing import NotRequired, TypedDict, Unpack

from sqlalchemy import insert, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.tables import Company
from src.enums import CompanyStatus, Taxation


class CreateCompanyRequest(TypedDict):
    name: str
    status: CompanyStatus
    taxation: NotRequired[Taxation]
    description: NotRequired[str]
    min_order: NotRequired[int]
    terms: NotRequired[str]
    photo: NotRequired[str]


async def create_company(
    session: AsyncSession, user_id: int, **kwargs: Unpack[CreateCompanyRequest]
) -> Company | None:
    stmt = insert(Company).values(user_id=user_id, **kwargs).returning(Company)
    company = await session.scalar(stmt)
    await session.flush()
    await session.refresh(company)
    return company


class GetByCompanyRequest(TypedDict):
    id: NotRequired[int]
    user_id: NotRequired[int]


async def get_company_by(
    session: AsyncSession, **kwargs: Unpack[GetByCompanyRequest]
) -> Company | None:
    query = select(Company).filter_by(**kwargs)
    company = await session.scalar(query)
    return company


class UpdateCompanyRequest(TypedDict):
    name: NotRequired[str]
    status: NotRequired[CompanyStatus]
    taxation: NotRequired[Taxation]
    min_order: NotRequired[int]
    terms: NotRequired[str]
    photo: NotRequired[str]
    description: NotRequired[str]


async def update_company(
    session: AsyncSession,
    company: Company,
    **data: Unpack[UpdateCompanyRequest],
) -> Company:
    stmt = update(Company).where(Company.id == company.id).values(**data)
    await session.execute(stmt)
    await session.flush()
    await session.refresh(company)
    return company
