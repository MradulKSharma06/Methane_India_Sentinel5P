# GDAS_METEOROLOGY Data Archive

**Purpose:** NOAA ARL GDAS1 (Global Data Assimilation System 1-degree) atmospheric meteorological archive.  
**Pipeline Role:** Supplies 3D wind, temperature, and geopotential height fields to drive HYSPLIT backward trajectories.  
**Input Prerequisites:** Direct FTP/HTTP download from NOAA ARL: ftp://arlftp.arlhq.noaa.gov/pub/archives/gdas1/  
**Expected Files:** `gdas1.monYY.wX files (weekly binary meteorological archives for study target periods).`  
**Governance Rules:** Read-only. Files must remain uncorrupted in original binary ARL format.  
**Responsible Script:** [`03_scripts/05_hysplit/01_generate_hysplit_control.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/05_hysplit/01_generate_hysplit_control.py)
