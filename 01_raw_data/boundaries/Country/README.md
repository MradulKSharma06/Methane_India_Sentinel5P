# BOUNDARIES/COUNTRY Data Archive

**Purpose:** National boundary polygon for the Republic of India (Survey of India / DataMeet aligned).  
**Pipeline Role:** Used to clip GEE rasters and generate uniform national research study extent.  
**Input Prerequisites:** ESRI Shapefile (.shp, .shx, .dbf, .prj) or GeoJSON in EPSG:4326.  
**Expected Files:** `India_Country_Boundary_2011.shp.`  
**Governance Rules:** Must strictly maintain official administrative cartographic boundaries.  
**Responsible Script:** [`03_scripts/02_preprocessing/02_clip_resample_rasters.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/02_preprocessing/02_clip_resample_rasters.py)
