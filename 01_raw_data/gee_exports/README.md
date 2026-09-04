# Google Earth Engine Raw Exports (`01_raw_data/gee_exports/`)

Contains raw, unclipped multi-temporal GeoTIFF composites retrieved from the Copernicus Sentinel-5P and ECMWF ERA5-Land archives via the Google Earth Engine Python/REST API.

## Subdirectories
- `ch4_monthly/`: Monthly composites (72 rasters: 2020-01 to 2025-12, `qa_value >= 0.5`).
- `ch4_seasonal/`: Seasonal composites (24 rasters: 4 fixed seasons per year).
- `ch4_yearly/`: Annual mean composites (6 rasters: 2020–2025).
- `no2_seasonal/`: Tropospheric NO2 seasonal grids (`qa_value >= 0.75`).
- `co_seasonal/`: Total column CO seasonal grids (`qa_value >= 0.5`).
- `era5_meteorology/`: Surface wind components ($u10, v10$) and precipitation ($tp$).
- `export_logs/`: JSON metadata sidecars detailing exact parameters for every exported raster.
