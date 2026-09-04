# CH4_SEASONAL Raw Archive

**Purpose:** Seasonal Sentinel-5P TROPOMI XCH4 composites across India (2020 to 2025).  
**Pipeline Role:** Fed into seasonal ANOVA/Kruskal-Wallis testing, co-pollutant analysis, and anomaly mapping.  
**Input Prerequisites:** Fixed season windows: Winter (DJF), PreMonsoon (MAM), Monsoon (JJAS), PostMonsoon (ON).  
**Expected Files:** `CH4_Seasonal_India_YYYY-[Winter|PreMonsoon|Monsoon|PostMonsoon].tif (24 files).`  
**Governance Rules:** Fixed 4-season spelling must be maintained across all 24 rasters.  
**Responsible Script:** [`03_scripts/01_gee_export/01_export_s5p_ch4.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/01_gee_export/01_export_s5p_ch4.py)
