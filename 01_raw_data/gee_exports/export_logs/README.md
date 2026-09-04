# EXPORT_LOGS Raw Archive

**Purpose:** JSON metadata sidecar files logged for every raster export from Google Earth Engine.  
**Pipeline Role:** Ensures scientific reproducibility by recording exact date bounds, asset IDs, scale, and CRS.  
**Input Prerequisites:** JSON format. One sidecar per export task matching raster filename stem.  
**Expected Files:** `Export log files: {RasterStem}.json containing metadata schema.`  
**Governance Rules:** Must be populated automatically on export task submission.  
**Responsible Script:** [`03_scripts/01_gee_export/*`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/01_gee_export/*)
