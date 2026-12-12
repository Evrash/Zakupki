from fastapi import APIRouter

from .manufacturer.view import router as manufacturer_router

router = APIRouter()
router.include_router(manufacturer_router, prefix="/manufacturer")