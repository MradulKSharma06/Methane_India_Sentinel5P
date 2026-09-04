# Pipeline Automation & Scientific Processing Scripts (`03_scripts/`)

This directory contains the modular Python automation scripts powering data retrieval, quality filtering, spatial attribution, statistical testing, atmospheric transport modeling, and figure generation.

## Execution Order of Operations

```
+-----------------------------------------------------------------------------------------------+
|                                      EXECUTION PIPELINE                                       |
+-----------------------------------------------------------------------------------------------+
|  Stage 1: GEE Data Export                                                                     |
|    -> 01_gee_export/01_export_s5p_ch4.py          (XCH4 monthly, seasonal, yearly composites)  |
|    -> 01_gee_export/02_export_s5p_no2_co.py       (Tropospheric NO2 and total CO seasonal)    |
|    -> 01_gee_export/03_export_era5_land.py        (ERA5-Land u10, v10, tp surface grids)      |
|                                                                                               |
|  Stage 2: Preprocessing & Harmonization                                                       |
|    -> 02_preprocessing/01_qa_qc_raster_check.py   (Validate qa_value >= 0.5 & nodata = -9999) |
|    -> 02_preprocessing/02_clip_resample_rasters.py (Clip to India boundary buffer in EPSG:4326)|
|    -> 02_preprocessing/03_compute_ch4_anomalies.py (Calculate 2020-2022 baseline & anomalies)|
|    -> 02_preprocessing/04_extract_zonal_timeseries.py (Extract district/state CSV time-series)|
|                                                                                               |
|  Stage 3: Spatial Attribution & Inventory Reconciliation                                      |
|    -> 03_attribution/01_build_district_attribution_matrix.py (Compound ST_CODE + DT_CODE join)|
|    -> 03_attribution/02_extract_edgar_sectors.py   (IPCC 1B1, 4A, 4C, 6A sector disaggregation)|
|    -> 03_attribution/03_hotspot_landcover_mine_overlay.py (Overlay GEM mines, WorldCover, FRP)|
|                                                                                               |
|  Stage 4: Statistical Modeling & Data Density                                                 |
|    -> 04_statistics/01_seasonal_data_density.py   (Quantify monsoon cloud observation gap)    |
|    -> 04_statistics/02_sens_slope_trend_analysis.py (Non-parametric trend regression + 95% CI)|
|    -> 04_statistics/03_seasonal_anova_kruskal.py  (Seasonal significance ANOVA/Kruskal-Wallis)|
|    -> 04_statistics/04_copollutant_correlation.py (Multi-pollutant correlation & TCCON check) |
|                                                                                               |
|  Stage 5: Atmospheric Transport & Bias Testing                                                |
|    -> 05_hysplit/01_generate_hysplit_control.py   (72-h backward runs at 500m, 1000m, 1500m)  |
|    -> 05_hysplit/02_trajectory_clustering_pscf_cwt.py (PSCF & CWT source probability rasters)|
|    -> 05_hysplit/03_jharia_terrain_bias_test.py   (Test coal vs. agriculture transport bias)  |
+-----------------------------------------------------------------------------------------------+
```

## Environment Setup & Reproduction

```powershell
# 1. Create and activate dedicated conda environment
conda create -n methane_india python=3.11 -y
conda activate methane_india

# 2. Install dependencies
pip install -r 03_scripts/requirements.txt

# 3. Authenticate Google Earth Engine
earthengine authenticate
```
