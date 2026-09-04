# VALIDATION/GOSAT Data Archive

**Purpose:** Greenhouse gases Observing SATellite (GOSAT TANSO-FTS) and Blended TROPOMI+GOSAT products (Balasus et al., 2023).  
**Pipeline Role:** Serves as secondary cross-satellite validation to confirm TROPOMI regional trends and check albedo artifacts.  
**Input Prerequisites:** NIES GOSAT Level 2 / Harvard Blended TROPOMI+GOSAT public repository.  
**Expected Files:** `GOSAT_XCH4_India_2020_2025.nc, Blended_TROPOMI_GOSAT_Monthly.nc.`  
**Governance Rules:** Evaluate spatial agreement over arid Western India and coal-mining basins.  
**Responsible Script:** [`03_scripts/04_statistics/02_sens_slope_trend_analysis.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/04_statistics/02_sens_slope_trend_analysis.py)
