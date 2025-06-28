
import strawberry
from fastapi import Request, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db

async def get_context(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    return {"db": db, "user": getattr(request.state, "user", None)}