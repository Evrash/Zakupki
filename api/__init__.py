from fastapi import APIRouter

from .manufacturer.view import router as manufacturer_router
from .supplier.view import router as supplier_router
from .department.view import router as department_router

router = APIRouter()

router.include_router(department_router, prefix="/department")
router.include_router(manufacturer_router, prefix="/manufacturer")
router.include_router(supplier_router, prefix="/supplier")
