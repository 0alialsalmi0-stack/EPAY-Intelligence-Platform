
GROUNDWATER_DATA_SOURCES = {
    "sentinel1_slc": {
        "provider": "ESA / Copernicus",
        "product": "Sentinel-1 SLC",
        "purpose": [
            "interferometric deformation analysis",
            "surface displacement monitoring"
        ],
        "status": "planned",
        "limitations": [
            "Requires suitable image pairs",
            "Requires phase processing and atmospheric corrections",
            "Deformation alone does not prove groundwater pumping"
        ]
    },
    "sentinel1_grd": {
        "provider": "ESA / Copernicus",
        "product": "Sentinel-1 GRD",
        "purpose": [
            "radar backscatter analysis",
            "surface change monitoring"
        ],
        "status": "planned",
        "limitations": [
            "GRD does not preserve interferometric phase",
            "Backscatter alone cannot confirm groundwater or wells",
            "Results depend on acquisition geometry and surface conditions"
        ]
    },
    "chirps_v3": {
        "provider": "UCSB Climate Hazards Center",
        "product": "CHIRPS v3",
        "nominal_resolution": "0.05 degree",
        "purpose": [
            "rainfall time series",
            "recharge context",
            "drought analysis"
        ],
        "status": "planned",
        "limitations": [
            "Not a 10-meter rainfall product",
            "Satellite and station estimates require local evaluation"
        ]
    },
    "grace_fo": {
        "provider": "NASA / GFZ",
        "product": "GRACE-FO",
        "temporal_resolution": "monthly",
        "purpose": [
            "regional terrestrial water storage changes",
            "long-term water storage trends"
        ],
        "status": "planned",
        "limitations": [
            "Coarse spatial resolution",
            "Measures total water storage changes, not groundwater alone",
            "Cannot identify individual wells"
        ]
    }
}


AGRICULTURE_DATA_SOURCES = {
    "sentinel2_l2a": {
        "provider": "ESA / Copernicus",
        "product": "Sentinel-2 Level-2A",
        "purpose": [
            "NDVI vegetation monitoring",
            "NDRE vegetation condition",
            "NDMI vegetation water content indicators",
            "crop and field change monitoring"
        ],
        "status": "planned",
        "limitations": [
            "Clouds and shadows require masking",
            "Red-edge and SWIR bands have 20-meter native resolution",
            "Vegetation indices do not directly measure crop yield"
        ]
    },
    "landsat_8_9": {
        "provider": "NASA / USGS",
        "product": "Landsat 8 and 9 Collection 2",
        "purpose": [
            "long-term vegetation monitoring",
            "land surface temperature",
            "thermal stress analysis"
        ],
        "status": "planned",
        "limitations": [
            "Optical observations are affected by clouds",
            "Thermal measurements have coarser native resolution than optical bands",
            "Land surface temperature is not equal to crop canopy temperature"
        ]
    },
    "soilgrids": {
        "provider": "ISRIC",
        "product": "SoilGrids",
        "purpose": [
            "soil texture context",
            "soil organic carbon context",
            "soil property mapping"
        ],
        "status": "planned",
        "limitations": [
            "Model-derived global soil estimates",
            "Not a substitute for field soil sampling",
            "Local accuracy must be evaluated"
        ]
    }
}


IRRIGATION_DATA_SOURCES = {
    "era5_land": {
        "provider": "Copernicus Climate Change Service",
        "product": "ERA5-Land",
        "purpose": [
            "meteorological time series",
            "reference evapotranspiration input variables",
            "soil water context"
        ],
        "status": "planned",
        "limitations": [
            "Coarse compared with individual farm scale",
            "Requires quality checks and unit conversion",
            "Not a direct measurement at the farm"
        ]
    },
    "gpm_imerg": {
        "provider": "NASA",
        "product": "GPM IMERG",
        "purpose": [
            "precipitation monitoring",
            "rainfall event context",
            "water balance input"
        ],
        "status": "planned",
        "limitations": [
            "Satellite precipitation estimates require local evaluation",
            "Not a substitute for rain gauges in every location"
        ]
    },
    "sentinel2_crop": {
        "provider": "ESA / Copernicus",
        "product": "Sentinel-2 Level-2A",
        "purpose": [
            "crop condition monitoring",
            "vegetation development tracking"
        ],
        "status": "planned",
        "limitations": [
            "Vegetation indices alone cannot calculate irrigation demand",
            "Cloud masking and crop-specific interpretation are required"
        ]
    }
}


HAZARD_DATA_SOURCES = {
    "nasadem": {
        "provider": "NASA",
        "product": "NASADEM",
        "purpose": [
            "terrain elevation",
            "slope and aspect",
            "drainage and watershed analysis"
        ],
        "status": "planned",
        "limitations": [
            "Elevation errors vary with terrain and land cover",
            "Small drainage features may not be represented"
        ]
    },
    "gpm_rainfall": {
        "provider": "NASA",
        "product": "GPM IMERG",
        "purpose": [
            "rainfall event monitoring",
            "storm and flood trigger context"
        ],
        "status": "planned",
        "limitations": [
            "Rainfall estimates have uncertainty",
            "Local gauge validation is recommended"
        ]
    },
    "sentinel1_flood": {
        "provider": "ESA / Copernicus",
        "product": "Sentinel-1 GRD",
        "purpose": [
            "flood extent mapping",
            "surface water change detection"
        ],
        "status": "planned",
        "limitations": [
            "Radar shadows and urban scattering can affect classification",
            "Permanent water must be distinguished from flood water",
            "A single image may be insufficient"
        ]
    },
    "sentinel2_hazards": {
        "provider": "ESA / Copernicus",
        "product": "Sentinel-2 Level-2A",
        "purpose": [
            "land cover mapping",
            "vegetation change",
            "post-event surface assessment"
        ],
        "status": "planned",
        "limitations": [
            "Cloud cover may prevent observation",
            "Optical data alone cannot confirm landslide movement"
        ]
    }
}


def get_groundwater_data_catalog():
    return {
        "module": "EPAY Groundwater Intelligence",
        "catalog_version": "0.2.0",
        "connection_status": "not_connected",
        "sources": GROUNDWATER_DATA_SOURCES
    }


def get_platform_data_catalog():
    return {
        "platform": "EPAY",
        "catalog_version": "0.2.0",
        "connection_status": "not_connected",
        "modules": {
            "groundwater": GROUNDWATER_DATA_SOURCES,
            "agriculture": AGRICULTURE_DATA_SOURCES,
            "irrigation": IRRIGATION_DATA_SOURCES,
            "hazards": HAZARD_DATA_SOURCES
        }
    }

