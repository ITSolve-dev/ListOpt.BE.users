import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from src.api.v1 import (
    auth_router,
    companies_router,
    permissions_router,
    users_router,
)
from src.db import Session
from src.deps import get_adapter, get_enforcer

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None]:
    try:
        async with Session() as session:
            adapter = await get_adapter(session)
            await adapter.create_table()
            enforcer = await get_enforcer(adapter)
            await enforcer.load_policy()
    except Exception as e:
        logging.warning(f"Error loading policies: {e}")
    yield


app = FastAPI(lifespan=lifespan, root_path="/api", root_path_in_servers=True)

app.include_router(auth_router, prefix="/v1")
app.include_router(users_router, prefix="/v1")
app.include_router(companies_router, prefix="/v1")
app.include_router(permissions_router, prefix="/v1")


@app.exception_handler(HTTPException)
async def exception_handler(_: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail.lower().replace(" ", "_").replace('"', "")
        },
    )
