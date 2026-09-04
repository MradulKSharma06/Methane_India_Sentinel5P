# BOUNDARIES/STATES Data Archive

**Purpose:** State administrative boundary polygon layer for India (Census 2011).  
**Pipeline Role:** Used for state-level zonal statistics, seasonal aggregation, and regional trend comparisons.  
**Input Prerequisites:** Shapefile / GeoJSON with standardized ST_CODE and ST_NAME fields.  
**Expected Files:** `India_States_2011.shp with 35 States / Union Territories.`  
**Governance Rules:** Attribute table must contain standardized 2-digit ST_CODE.  
**Responsible Script:** [`03_scripts/02_preprocessing/04_extract_zonal_timeseries.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/02_preprocessing/04_extract_zonal_timeseries.py)
