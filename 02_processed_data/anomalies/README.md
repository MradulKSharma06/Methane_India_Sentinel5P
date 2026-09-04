# ANOMALIES Processed Archive

**Purpose:** Absolute (ppb) and relative (%) methane anomaly rasters computed relative to 2020-2022 baseline.  
**Pipeline Role:** Isolates local and regional emission enhancements above background atmospheric mixing ratios.  
**Input Prerequisites:** Clipped monthly and seasonal rasters from rasters_clipped/.  
**Expected Files:** `CH4_AbsAnomaly_YYYY_vs_2020-2022Baseline.tif, CH4_RelAnomaly_YYYY-Season_vs_Baseline.tif.`  
**Governance Rules:** State both target period and baseline explicitly in the filename. Formula: Anomaly = Target - Baseline.  
**Responsible Script:** [`03_scripts/02_preprocessing/03_compute_ch4_anomalies.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/02_preprocessing/03_compute_ch4_anomalies.py)
