# TABULAR_TIME_SERIES Processed Archive

**Purpose:** Extracted monthly and seasonal zonal statistics aggregated by national, state, and district levels.  
**Pipeline Role:** Serves as the numerical backbone for statistical trend regression, ANOVA testing, and time-series plots.  
**Input Prerequisites:** Clipped rasters and administrative boundary shapefiles.  
**Expected Files:** `CH4_TimeSeries_Monthly_Districts_2020-2025.csv, CH4_TimeSeries_Seasonal_States.csv.`  
**Governance Rules:** Mandatory compound primary key (COMP_KEY = ST_CODE + '_' + DT_CODE) on all district rows.  
**Responsible Script:** [`03_scripts/02_preprocessing/04_extract_zonal_timeseries.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/02_preprocessing/04_extract_zonal_timeseries.py)
