
def _source(
    provider,
    product,
    source_url,
    spatial_resolution,
    temporal_resolution,
    coverage,
    purpose,
    limitations,
    metadata_note=None,
):
    return {
        "provider": provider,
        "product": product,
        "source_url": source_url,
        "spatial_resolution": spatial_resolution,
        "temporal_resolution": temporal_resolution,
        "coverage": coverage,
        "purpose": purpose,
        "status": "planned",
        "limitations": limitations,
        "metadata_note": metadata_note,
    }


GROUNDWATER_DATA_SOURCES = {
    "sentinel1_slc": _source(
        provider="ESA / Copernicus",
        product="Sentinel-1 Level-1 SLC",
        source_url="https://dataspace.copernicus.eu/",
        spatial_resolution=(
            "IW mode: approximately 2.7-3.5 m range "
            "by 22 m azimuth; mode-dependent"
        ),
        temporal_resolution=(
            "Acquisition-dependent; no guaranteed interval"
        ),
        coverage="Global acquisition archive; scene and orbit dependent",
        purpose=[
            "interferometric deformation analysis",
            "surface displacement monitoring",
            "interferometric coherence analysis",
        ],
        limitations=[
            "Requires suitable image pairs",
            "Requires phase processing and atmospheric corrections",
            "Deformation alone does not prove groundwater pumping",
            "Coherence may be reduced by vegetation and surface changes",
        ],
        metadata_note=(
            "SLC preserves complex phase information. "
            "Resolution depends on acquisition mode and geometry."
        ),
    ),

    "sentinel1_grd": _source(
        provider="ESA / Copernicus",
        product="Sentinel-1 Level-1 GRD",
        source_url="https://dataspace.copernicus.eu/",
        spatial_resolution=(
            "IW high-resolution mode: approximately "
            "20 m x 22 m effective resolution; "
            "10 m pixel spacing"
        ),
        temporal_resolution=(
            "Acquisition-dependent; revisit is not guaranteed "
            "for every location"
        ),
        coverage="Global acquisition archive; scene and orbit dependent",
        purpose=[
            "radar backscatter analysis",
            "surface change monitoring",
            "flood extent mapping",
        ],
        limitations=[
            "GRD does not preserve interferometric phase",
            "Backscatter alone cannot confirm groundwater or wells",
            "Results depend on acquisition geometry and surface conditions",
        ],
        metadata_note=(
            "Effective spatial resolution is not the same "
            "as pixel spacing. Values shown refer to IW high-resolution."
        ),
    ),

    "chirps_v3": _source(
        provider="UCSB Climate Hazards Center",
        product="CHIRPS v3",
        source_url="https://www.chc.ucsb.edu/data/chirps3",
        spatial_resolution="0.05 degree grid; approximately 5 km",
        temporal_resolution="Daily, pentadal, and monthly products",
        coverage="60 degrees north to 60 degrees south; all longitudes",
        purpose=[
            "rainfall time series",
            "recharge context",
            "drought analysis",
        ],
        limitations=[
            "Not a 10-meter rainfall product",
            "Satellite and station estimates require local evaluation",
            "Grid spacing does not represent actual rainfall accuracy",
        ],
        metadata_note=(
            "CHIRPS v3 combines satellite estimates and station observations. "
            "Spatial distance in kilometers varies with latitude."
        ),
    ),

    "grace_fo": _source(
        provider="NASA / GFZ",
        product="GRACE-FO",
        source_url="https://grace.jpl.nasa.gov/data/get-data/",
        spatial_resolution=(
            "Coarse regional scale; effective resolution "
            "depends on the selected mascon or spherical harmonic product"
        ),
        temporal_resolution="Monthly",
        coverage="Global",
        purpose=[
            "regional terrestrial water storage changes",
            "long-term water storage trends",
            "regional groundwater storage context",
        ],
        limitations=[
            "Coarse spatial resolution",
            "Measures total water storage changes, not groundwater alone",
            "Cannot identify individual wells",
            "Requires hydrological interpretation to estimate groundwater changes",
        ],
        metadata_note=(
            "GRACE-FO is a regional water-storage indicator, "
            "not a local well detection instrument."
        ),
    ),
}


AGRICULTURE_DATA_SOURCES = {
    "sentinel2_l2a": _source(
        provider="ESA / Copernicus",
        product="Sentinel-2 Level-2A",
        source_url="https://dataspace.copernicus.eu/",
        spatial_resolution=(
            "10 m, 20 m, and 60 m depending on spectral band"
        ),
        temporal_resolution=(
            "Nominal 5-day revisit; actual usable observations "
            "depend on coverage and clouds"
        ),
        coverage=(
    "Land areas from approximately 56 degrees south "
    "to 84 degrees north; acquisition coverage varies by location"
),
        purpose=[
            "NDVI vegetation monitoring",
            "NDRE vegetation condition",
            "NDMI vegetation water content indicators",
            "crop and field change monitoring",
        ],
        limitations=[
            "Clouds and shadows require masking",
            "Red-edge and SWIR bands have 20-meter native resolution",
            "Atmospheric correction and quality screening are required",
            "Vegetation indices do not directly measure crop yield",
        ],
        metadata_note=(
            "Do not resample 20 m bands to 10 m and describe "
            "them as native 10 m observations."
        ),
    ),

    "landsat_8_9": _source(
        provider="NASA / USGS",
        product="Landsat 8 and 9 Collection 2",
        source_url=(
            "https://www.usgs.gov/landsat-missions/landsat-collection-2"
        ),
        spatial_resolution=(
            "OLI multispectral: 30 m; panchromatic: 15 m; "
            "TIRS thermal: 100 m native"
        ),
        temporal_resolution=(
            "16 days per satellite; approximately 8-day "
            "offset between Landsat 8 and 9"
        ),
        coverage="Global land and nearshore coastal observations",
        purpose=[
            "long-term vegetation monitoring",
            "land surface temperature",
            "thermal stress analysis",
        ],
        limitations=[
            "Optical observations are affected by clouds",
            "Thermal measurements have 100 m native resolution",
            "Resampled thermal pixels do not become 30 m observations",
            "Land surface temperature is not equal to crop canopy temperature",
        ],
        metadata_note=(
            "Always preserve the native resolution of each sensor "
            "when reporting analysis results."
        ),
    ),

    "soilgrids": _source(
        provider="ISRIC",
        product="SoilGrids",
        source_url="https://soilgrids.org/",
        spatial_resolution="250 m",
        temporal_resolution=(
            "Model-derived soil maps; not a regular satellite time series"
        ),
        coverage="Global terrestrial coverage",
        purpose=[
            "soil texture context",
            "soil organic carbon context",
            "soil property mapping",
        ],
        limitations=[
            "Model-derived global soil estimates",
            "Not a substitute for field soil sampling",
            "Local accuracy must be evaluated",
            "Soil properties vary within individual farms",
        ],
        metadata_note=(
            "Use as background soil information, not as a direct "
            "measurement of the current field condition."
        ),
    ),
}


IRRIGATION_DATA_SOURCES = {
    "era5_land": _source(
        provider="Copernicus Climate Change Service",
        product="ERA5-Land",
        source_url=(
            "https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land"
        ),
        spatial_resolution="0.1 degree grid; approximately 9 km native resolution",
        temporal_resolution="Hourly",
        coverage="Global",
        purpose=[
            "meteorological time series",
            "reference evapotranspiration input variables",
            "soil water context",
        ],
        limitations=[
            "Coarse compared with individual farm scale",
            "Requires quality checks and unit conversion",
            "Not a direct measurement at the farm",
            "Model estimates contain uncertainty",
        ],
        metadata_note=(
            "ERA5-Land is a land reanalysis dataset. "
            "It is not a local weather-station observation."
        ),
    ),

    "gpm_imerg": _source(
        provider="NASA",
        product="GPM IMERG",
        source_url="https://gpm.nasa.gov/data/imerg",
        spatial_resolution="0.1 degree grid; approximately 10 km",
        temporal_resolution="30 minutes; daily and monthly products also available",
        coverage="Approximately 60 degrees north to 60 degrees south",
        purpose=[
            "precipitation monitoring",
            "rainfall event context",
            "water balance input",
        ],
        limitations=[
            "Satellite precipitation estimates require local evaluation",
            "Not a substitute for rain gauges in every location",
            "Extreme rainfall estimates may contain substantial uncertainty",
        ],
        metadata_note=(
            "IMERG has Early, Late, and Final processing runs "
            "with different latency and input availability."
        ),
    ),

    "sentinel2_crop": _source(
        provider="ESA / Copernicus",
        product="Sentinel-2 Level-2A",
        source_url="https://dataspace.copernicus.eu/",
        spatial_resolution="10 m, 20 m, and 60 m depending on spectral band",
        temporal_resolution=(
            "Nominal 5-day revisit; cloud-free observations vary"
        ),
        coverage=(
    "Land areas from approximately 56 degrees south "
    "to 84 degrees north; acquisition coverage varies by location"
),
        purpose=[
            "crop condition monitoring",
            "vegetation development tracking",
            "field-level vegetation indices",
        ],
        limitations=[
            "Vegetation indices alone cannot calculate irrigation demand",
            "Cloud masking and crop-specific interpretation are required",
            "Red-edge and SWIR bands have 20-meter native resolution",
        ],
        metadata_note=(
            "Crop water demand requires additional crop, weather, "
            "and evapotranspiration information."
        ),
    ),
}


HAZARD_DATA_SOURCES = {
    "nasadem": _source(
        provider="NASA",
        product="NASADEM",
        source_url=(
            "https://lpdaac.usgs.gov/products/nasadem_hgtv001/"
        ),
        spatial_resolution="1 arc-second; approximately 30 m",
        temporal_resolution="Static elevation model",
        coverage="Approximately 56 degrees south to 60 degrees north",
        purpose=[
            "terrain elevation",
            "slope and aspect",
            "drainage and watershed analysis",
        ],
        limitations=[
            "Elevation errors vary with terrain and land cover",
            "Small drainage features may not be represented",
            "A DEM does not directly describe current flood conditions",
        ],
        metadata_note=(
            "Terrain derivatives depend on DEM quality, "
            "projection, resolution, and processing method."
        ),
    ),

    "gpm_rainfall": _source(
        provider="NASA",
        product="GPM IMERG",
        source_url="https://gpm.nasa.gov/data/imerg",
        spatial_resolution="0.1 degree grid; approximately 10 km",
        temporal_resolution="30 minutes; daily and monthly products also available",
        coverage="Approximately 60 degrees north to 60 degrees south",
        purpose=[
            "rainfall event monitoring",
            "storm and flood trigger context",
        ],
        limitations=[
            "Rainfall estimates have uncertainty",
            "Local gauge validation is recommended",
            "Grid data may not capture every local rainfall variation",
        ],
        metadata_note=(
            "Use product-specific quality information and "
            "distinguish near-real-time from Final Run data."
        ),
    ),

    "sentinel1_flood": _source(
        provider="ESA / Copernicus",
        product="Sentinel-1 GRD",
        source_url="https://dataspace.copernicus.eu/",
        spatial_resolution=(
            "IW high-resolution mode: approximately "
            "20 m x 22 m effective resolution; "
            "10 m pixel spacing"
        ),
        temporal_resolution="Acquisition-dependent",
        coverage="Global acquisition archive; scene and orbit dependent",
        purpose=[
            "flood extent mapping",
            "surface water change detection",
        ],
        limitations=[
            "Radar shadows and urban scattering can affect classification",
            "Permanent water must be distinguished from flood water",
            "A single image may be insufficient",
            "Vegetation and soil moisture can affect radar response",
        ],
        metadata_note=(
            "Flood mapping requires suitable pre-event and post-event "
            "observations and a validated classification method."
        ),
    ),

    "sentinel2_hazards": _source(
        provider="ESA / Copernicus",
        product="Sentinel-2 Level-2A",
        source_url="https://dataspace.copernicus.eu/",
        spatial_resolution="10 m, 20 m, and 60 m depending on spectral band",
        temporal_resolution="Nominal 5-day revisit; cloud-free observations vary",
        coverage=(
    "Land areas from approximately 56 degrees south "
    "to 84 degrees north; acquisition coverage varies by location"
),
        purpose=[
            "land cover mapping",
            "vegetation change",
            "post-event surface assessment",
        ],
        limitations=[
            "Cloud cover may prevent observation",
            "Optical data alone cannot confirm landslide movement",
            "Terrain shadow and seasonal vegetation changes affect interpretation",
        ],
        metadata_note=(
            "Use as supporting evidence for land-cover and "
            "post-event analysis, not as direct displacement measurement."
        ),
    ),
}


def get_groundwater_data_catalog():
    return {
        "module": "EPAY Groundwater Intelligence",
        "catalog_version": "0.2.0",
        "connection_status": "not_connected",
        "sources": GROUNDWATER_DATA_SOURCES,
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
            "hazards": HAZARD_DATA_SOURCES,
        },
    }
