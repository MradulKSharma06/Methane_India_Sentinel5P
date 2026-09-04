# 05_HYSPLIT Module

**Purpose:** NOAA HYSPLIT 72-hour backward trajectory configuration, PSCF/CWT source ranking, and Jharia terrain-bias testing.  
**Pipeline Role:** Provides atmospheric transport physics to isolate upwind sources and evaluate coal-vs-agriculture bias.  
**Input Prerequisites:** NOAA GDAS1 meteorology, top-decile anomaly dates, Jharia coalfield coordinates.  
**Scripts Contained:** `01_generate_hysplit_control.py, 02_trajectory_clustering_pscf_cwt.py, 03_jharia_terrain_bias_test.py`  
**Governance Rules:** Run trajectories at 3 vertical levels (500m, 1000m, 1500m AGL). Apply weight function W(n_ij) in PSCF.  
**Responsible Pipeline Stage:** Executed fifth in pipeline.
