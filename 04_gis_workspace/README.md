# Master QGIS Workspace (`04_gis_workspace/`)

This directory contains the central QGIS master project file used for visual auditing, spatial layer overlay, and high-resolution cartographic composition.

## Files
- [`Methane_India_Master.qgs`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/04_gis_workspace/Methane_India_Master.qgs): Standalone QGIS project file configured with predefined layer tree groups and standardized symbology palettes.
- [`folder_description.txt`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/04_gis_workspace/folder_description.txt): Plain-text descriptor.

## Pre-Configured Layer Tree Hierarchy in QGIS
1. **Administrative Boundaries (Top Group)**
   - National Boundary (Outline)
   - State Boundaries (Subtle gray stroke)
   - District Boundaries (Labelled with compound key `ST_CODE_DT_CODE`)
2. **Atmospheric Transport & Hotspots**
   - HYSPLIT 72-h Backward Trajectory Vectors (500m, 1000m, 1500m AGL)
   - Potential Source Contribution Function (PSCF) Raster Grid
   - Vector Hotspots (2-sigma contours & centroids)
3. **Auxiliary & Sectoral Infrastructure**
   - GEM Global Coal Mine Tracker (Points classified by status & capacity)
   - NASA FIRMS Active Fire Detections (FRP proportional symbols)
   - ESA WorldCover 10m Cropland & Wetland Masks
4. **Sentinel-5P TROPOMI & Reanalysis Grids**
   - S5P XCH4 Multi-Year Baseline & Anomalies (Viridis / Plasma colormaps, 1600-2000 ppb)
   - S5P Tropospheric NO2 Seasonal Composites
   - S5P Total Column CO Seasonal Composites
   - ERA5-Land 10m Wind Vectors (Arrows)
5. **Basemap Reference (Bottom Group)**
   - OpenStreetMap / CartoDB Positron Dark Matter
