
from app.modules.data_catalog import (
    get_platform_data_catalog,
)
from app.schemas.ingestion import DataAcquisitionRequest


MODULE_CATALOG_KEYS = {
    "groundwater": "groundwater",
    "agriculture": "agriculture",
    "irrigation": "irrigation",
    "hazards": "hazards",
}


def resolve_acquisition_source(
    request: DataAcquisitionRequest,
) -> dict:
    """
    Resolve a requested source against the official EPAY catalog.

    This function validates catalog membership only.
    It does not download or process satellite data.
    """

    catalog = get_platform_data_catalog()

    module_key = MODULE_CATALOG_KEYS.get(
        request.module.value
    )

    if module_key is None:
        raise ValueError(
            f"Unsupported acquisition module: {request.module.value}"
        )

    module_sources = catalog["modules"].get(
        module_key,
        {},
    )

    source = module_sources.get(request.source_id)

    if source is None:
        raise ValueError(
            "The requested source is not registered "
            "for this module."
        )

    return {
        "module": request.module.value,
        "source_id": request.source_id,
        "source": source,
        "catalog_version": catalog["catalog_version"],
        "connection_status": catalog["connection_status"],
        "acquisition_status": "not_started",
    }
