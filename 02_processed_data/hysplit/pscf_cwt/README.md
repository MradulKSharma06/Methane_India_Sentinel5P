# HYSPLIT/PSCF_CWT Processed Archive

**Purpose:** Gridded Potential Source Contribution Function (PSCF) and Concentration-Weighted Trajectory (CWT) rasters.  
**Pipeline Role:** Transforms individual trajectory lines into a statistically robust spatial probability surface of emission sources.  
**Input Prerequisites:** Trajectory endpoint files and co-located satellite methane anomaly observations.  
**Expected Files:** `PSCF_Grid_Jharia_72h.tif, CWT_Grid_India_2020-2025.tif.`  
**Governance Rules:** Grid resolution: 0.25 deg. Weighting function W(n_ij) applied to reduce small-sample statistical noise.  
**Responsible Script:** [`03_scripts/05_hysplit/02_trajectory_clustering_pscf_cwt.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/05_hysplit/02_trajectory_clustering_pscf_cwt.py)
