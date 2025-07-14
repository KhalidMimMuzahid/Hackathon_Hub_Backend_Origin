from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.utils.get_auth import get_auth
from app.responses.models import Response
from app.responses.handler import create_response
from app.exceptions.models import CustomError
router = APIRouter(prefix="/scoring", tags=["Scoring"])

# Simplified endpoints for now - will be enhanced later
@router.get("/test")
async def test_scoring_endpoint():
    """
    Test endpoint to verify scoring router is working
    """
    return {"message": "Scoring system is ready for implementation"}
