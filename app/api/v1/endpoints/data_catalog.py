
from fastapi import APIRouter

from app.modules.data_catalog import (
    get_groundwater_data_catalog,
    get_platform_data_catalog,
)

router = APIRouter(
    prefix="/data-catalog",
    tags=["Data Sources"],
)


@router.get("/")
def platform_data_catalog():
    return get_platform_data_catalog()


@router.get("/groundwater")
def groundwater_data_catalog():
    return get_groundwater_data_catalog()

