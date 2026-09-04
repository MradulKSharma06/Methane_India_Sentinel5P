# ATTRIBUTION Processed Archive

**Purpose:** Comprehensive district-level attribution matrix linking methane anomalies to candidate sources.  
**Pipeline Role:** Determines fractional attribution of methane enhancements to coal mining, rice, livestock, and waste.  
**Input Prerequisites:** Zonal statistics, GEM coal mine database, WorldCover 10m cropland, and EDGAR sectoral extractions.  
**Expected Files:** `Attribution_DistrictMatrix_India_2020-2025_CompoundJoined.csv.`  
**Governance Rules:** MANDATORY RULE: Spatial join must use compound key (ST_CODE + DT_CODE) with row-count assertion.  
**Responsible Script:** [`03_scripts/03_attribution/01_build_district_attribution_matrix.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/03_attribution/01_build_district_attribution_matrix.py)
