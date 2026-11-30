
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


def get_groundwater_data_catalog():
    return {
        "module": "EPAY Groundwater Intelligence",
        "catalog_version": "0.1.0",
        "connection_status": "not_connected",
        "sources": GROUNDWATER_DATA_SOURCES
    }
