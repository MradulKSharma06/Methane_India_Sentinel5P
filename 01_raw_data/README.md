# Immutable Raw Data Repository (`01_raw_data/`)

> [!CAUTION]
> **GOVERNANCE RULE 1: WRITE-ONCE, READ-ONLY AFTER CREATION.**
> No script or automation workflow is permitted to modify, edit, reproject in-place, or delete any file in this directory tree. All preprocessing, clipping, and transformations must write to [`02_processed_data/`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/02_processed_data/).

## Directory Organization

```
01_raw_data/
|
+-- gee_exports/             <- Satellite rasters exported directly from Google Earth Engine
|   +-- ch4_monthly/         <- Monthly composites (2020-01 to 2025-12), qa_value >= 0.5
|   +-- ch4_seasonal/        <- 4-season composites (Winter, PreMonsoon, Monsoon, PostMonsoon)
|   +-- ch4_yearly/          <- Calendar year composites (2020 to 2025)
|   +-- no2_seasonal/        <- S5P Tropospheric NO2 seasonal composites
|   +-- co_seasonal/         <- S5P Total Column CO seasonal composites
|   +-- era5_meteorology/    <- ERA5-Land monthly/seasonal wind (u10, v10) & precipitation (tp)
|   +-- export_logs/         <- JSON metadata sidecars recording GEE task parameters
|
+-- gdas_meteorology/        <- NOAA ARL GDAS1 weekly atmospheric files driving HYSPLIT
+-- auxiliary/               <- Sectoral, land-use, and emission inventory reference data
|   +-- landcover/           <- ESA WorldCover (10m) & MODIS MCD12Q1 Land Cover
|   +-- coal_mines/          <- Global Energy Monitor (GEM) Global Coal Mine Tracker
|   +-- edgar_inventory/     <- EDGAR v8.0 gridded emissions disaggregated by IPCC sector
|   +-- nasa_firms/          <- Active fire detections and Fire Radiative Power (FRP)
|   +-- livestock/           <- Gridded Livestock of the World (GLW v4) densities
|   +-- rice_crop_calendar/  <- IRRI / ICAR cropping calendars for Indian paddy states
|   +-- wetlands/            <- Global Lakes and Wetlands Database (GLWD)
|
+-- validation/              <- Ground-truth and cross-sensor validation data
|   +-- tccon/               <- Total Carbon Column Observing Network ground observations
|   +-- gosat/               <- GOSAT / Blended TROPOMI+GOSAT comparison datasets
|
+-- boundaries/              <- Standardized administrative spatial boundaries
    +-- Country/             <- Survey of India / DataMeet National Boundary
    +-- States/              <- State boundaries with standardized ST_CODE
    +-- Districts/           <- District boundaries with standardized ST_CODE & DT_CODE
```
