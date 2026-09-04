# Intermediate Processed Data (`02_processed_data/`)

> [!IMPORTANT]
> **FULL SCIENTIFIC REPRODUCIBILITY GUARANTEE:**
> Every file residing in this folder tree is programmatically generated from [`01_raw_data/`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/01_raw_data/) by scripts located in [`03_scripts/`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/). No manual editing, manual cropping, or ad-hoc spreadsheet adjustments are permitted.

## Directory Organization

```
02_processed_data/
|
+-- quality_filtered/     <- Explicitly QA-passed rasters with nodata sentinels enforced (-9999.0)
+-- rasters_clipped/      <- Standardized rasters clipped to India administrative boundary buffer
+-- anomalies/            <- Absolute and relative spatial anomalies against 2020-2022 baseline
+-- vector_hotspots/      <- Extracted hotspot polygons, contours, centroids, and peak attributes
+-- tabular_time_series/  <- Monthly and seasonal zonal mean time-series (by state and district)
+-- attribution/          <- District-level attribution matrices using compound keys (ST_CODE + DT_CODE)
+-- statistics/           <- Mann-Kendall / Sen's slope tables, ANOVA tests, and correlation outputs
+-- hysplit/              <- Atmospheric transport trajectory lines and PSCF / CWT source ranking grids
    +-- trajectories/     <- Parsed GeoJSON and CSV backward trajectories
    +-- pscf_cwt/         <- Gridded Potential Source Contribution Function and CWT rasters
```
