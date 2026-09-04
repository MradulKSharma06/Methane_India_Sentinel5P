# ERA5_METEOROLOGY Raw Archive

**Purpose:** Monthly and seasonal ERA5-Land surface meteorological grids (u10, v10, tp, blh).  
**Pipeline Role:** Used for plume offset analysis, seasonal dispersion diagnostics, and wind vector overlays.  
**Input Prerequisites:** GEE Collection: ECMWF/ERA5_LAND/MONTHLY_BY_HOUR. Band u10, v10, tp.  
**Expected Files:** `ERA5_Monthly_India_YYYY-MM.tif and ERA5_Seasonal_India_YYYY-Season.tif.`  
**Governance Rules:** Bilinear resampling to align with S5P 0.01 deg grid. Explicit units check: wind m/s, tp mm.  
**Responsible Script:** [`03_scripts/01_gee_export/03_export_era5_land.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/01_gee_export/03_export_era5_land.py)
