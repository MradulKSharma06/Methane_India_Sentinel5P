# VALIDATION/TCCON Data Archive

**Purpose:** Total Carbon Column Observing Network (TCCON) ground-based Fourier Transform Spectrometer XCH4 observations.  
**Pipeline Role:** Provides ground-truth validation benchmark for Sentinel-5P TROPOMI column retrievals.  
**Input Prerequisites:** TCCON Data Archive (Caltech): https://tccon-wiki.caltech.edu/. Nearest regional stations.  
**Expected Files:** `TCCON_{StationName}_XCH4_2020_2025.csv / .nc files. Explicitly note lack of in-situ stations inside India.`  
**Governance Rules:** State limitation clearly: nearest stations outside India used for transfer validation (Sha et al., 2021).  
**Responsible Script:** [`03_scripts/04_statistics/04_copollutant_correlation.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/04_statistics/04_copollutant_correlation.py)
