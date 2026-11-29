# Comprehensive Data Dictionary & Schema Specifications

This document defines the complete catalog of satellite products, meteorological reanalyses, auxiliary layers, and administrative boundaries utilized across the **Methane Over India (2020–2025)** research pipeline.

---

## 1. Satellite Remote Sensing Products

### 1.1 Sentinel-5P TROPOMI Methane ($XCH_4$)
- **Collection ID (GEE):** `COPERNICUS/S5P/OFFL/L3_CH4`
- **Primary Band:** `CH4_column_volume_mixing_ratio_dry_air_bias_corrected`
- **Quality Band:** `qa_value`
- **Physical Units:** Parts per billion ($ppb$)
- **Native Spatial Resolution:** $5.5 \times 7\text{ km}^2$ (nadir) (~0.01° grid spacing)
- **Temporal Resolution:** Daily overpass (~13:30 local solar time)
- **Quality Filter Threshold:** `qa_value >= 0.5` (Strict: applied **prior** to temporal/spatial compositing in GEE)
- **Valid Data Range:** $1600.0 - 2200.0\text{ ppb}$
- **Nodata Sentinel:** `NaN` / `-9999.0`

### 1.2 Sentinel-5P TROPOMI Nitrogen Dioxide ($NO_2$)
- **Collection ID (GEE):** `COPERNICUS/S5P/OFFL/L3_NO2`
- **Primary Band:** `tropospheric_NO2_column_number_density`
- **Quality Band:** `qa_value`
- **Physical Units:** $mol / m^2$
- **Native Spatial Resolution:** $3.5 \times 5.5\text{ km}^2$ (~0.01° grid spacing)
- **Quality Filter Threshold:** `qa_value >= 0.75` (cloud radiance fraction < 0.5, snow/ice free)
- **Role:** High-temperature combustion and fossil-fuel copollutant tracer (discriminates coal/industrial plumes).

### 1.3 Sentinel-5P TROPOMI Carbon Monoxide ($CO$)
- **Collection ID (GEE):** `COPERNICUS/S5P/OFFL/L3_CO`
- **Primary Band:** `CO_column_number_density`
- **Quality Band:** `qa_value`
- **Physical Units:** $mol / m^2$
- **Native Spatial Resolution:** $5.5 \times 7\text{ km}^2$ (~0.01° grid spacing)
- **Quality Filter Threshold:** `qa_value >= 0.5`
- **Role:** Incomplete combustion tracer (distinguishes agricultural residue/biomass burning from enteric/coal sources).

---

## 2. Atmospheric & Meteorological Data

### 2.1 ECMWF ERA5-Land Reanalysis
- **Collection ID (GEE):** `ECMWF/ERA5_LAND/MONTHLY_BY_HOUR` / `ECMWF/ERA5_LAND/HOURLY`
- **Variables Extracted:**
  - `u_component_of_wind_10m` ($u10$): Zonal wind speed ($m / s$)
  - `v_component_of_wind_10m` ($v10$): Meridional wind speed ($m / s$)
  - `total_precipitation_hourly` ($tp$): Precipitation depth ($m$)
  - `surface_pressure` ($sp$): Surface pressure ($Pa$)
  - `boundary_layer_height` ($blh$): Planetary boundary layer height ($m$)
- **Native Spatial Resolution:** $0.1^\circ \times 0.1^\circ$ (~9 km)
- **Resampling Strategy:** Bilinear interpolation to 0.01° grid aligned with S5P composites.

### 2.2 NOAA ARL GDAS1 Meteorology (HYSPLIT Driving Input)
- **Source:** NOAA Air Resources Laboratory (ARL) FTP/HTTP Server
- **Grid:** Global Data Assimilation System ($1^\circ \times 1^\circ$, 3-hourly, 23 pressure levels)
- **Role:** Driving 3D wind vectors for 72-hour backward trajectories in HYSPLIT.

---

## 3. Auxiliary Geospatial Layers

### 3.1 Land Cover Datasets
- **ESA WorldCover 10m:**
  - **GEE Asset:** `ESA/WorldCover/v100` (2020) and `ESA/WorldCover/v200` (2021)
  - **Classes:** 10: Tree cover, 20: Shrubland, 30: Grassland, 40: Cropland, 50: Built-up, 60: Bare/sparse, 80: Open water, 90: Herbaceous wetland, 95: Mangroves.
- **MODIS Land Cover Dynamics:**
  - **GEE Asset:** `MODIS/061/MCD12Q1` (Annual 500m)

### 3.2 Global Coal Mine Tracker (GEM)
- **Source:** Global Energy Monitor (GEM) Global Coal Mine Tracker
- **Key Attributes:**
  - `mine_name`: Name of opencast/underground mining complex
  - `coal_basin`: Geologic coal basin (e.g., Jharia, Raniganj, Bokaro, Singrauli)
  - `status`: Operating, Proposed, Cancelled, Closed
  - `capacity_mtpa`: Annual design extraction capacity ($Mt / a$)
  - `coal_rank`: Bituminous, Anthracite, Sub-bituminous, Lignite
  - `latitude`, `longitude`: Decimal degrees (WGS 84)

### 3.3 EDGAR v8.0 Bottom-Up Emissions
- **Source:** Emissions Database for Global Atmospheric Research (JRC)
- **Grid:** $0.1^\circ \times 0.1^\circ$ annual gridded fluxes ($kg\ CH_4 / m^2 / s$)
- **Target IPCC Sectors:**
  - `IPCC 1B1`: Fugitive emissions from solid fuels (Coal mining & post-mining)
  - `IPCC 1A1`: Energy industries (Combustion)
  - `IPCC 4A`: Enteric fermentation
  - `IPCC 4B`: Manure management
  - `IPCC 4C`: Rice cultivation
  - `IPCC 6A`: Solid waste disposal on land (Landfills & open dumps)
  - `IPCC 6B`: Wastewater treatment and discharge

### 3.4 Active Fire & Thermal Anomalies (NASA FIRMS)
- **Source:** NASA LANCE FIRMS (MODIS Collection 6.1 and VIIRS S-NPP/NOAA-20 375m)
- **Attributes:** `latitude`, `longitude`, `acq_date`, `acq_time`, `frp` (Fire Radiative Power in $MW$), `confidence`.

### 3.5 Landfills & Solid Waste Disposal Sites (IPCC Sector 6A)
- **Sources:**
  - Hand-verified catalog of literature-confirmed Indian mega-dumpsites (`india_landfill_sites.csv`)
  - OpenStreetMap national geospatial extract (`osm_landfill_extract.geojson` via Overpass API query `landuse=landfill`)
  - VIIRS Nighttime Lights / Thermal anomalies (`NOAA/VIIRS/DNB`)
- **Key Attributes (`india_landfill_sites.csv`):**
  - `site_name`: Name of municipal dumpsite / landfill facility (String)
  - `city`: Host metropolitan municipality (String)
  - `state`: State / Union Territory (String)
  - `latitude`, `longitude`: Coordinate in decimal degrees, WGS 84 (`EPSG:4326`) (Float)
  - `operator`: Municipal administrative authority or private concessionaire (String)
  - `capacity_tpd`: Waste receipt capacity or legacy accumulation in metric tonnes per day ($TPD$) (String/Float)
  - `source_reference`: Key peer-reviewed publication or regulatory report (String)
  - `coordinate_confidence`: Spatial certainty grade (`High` for satellite imagery / peer-reviewed confirmed) (String)
- **Co-Pollutant Source Discrimination Signature:**
  - Distinctive biogenic/anaerobic solid waste signature: $\Delta XCH_4 > 0$ with $\Delta NO_2 \approx 0$ (near zero).
  - Contrasts with fossil fuel combustion ($\Delta XCH_4 > 0, \Delta NO_2 \gg 0$) and biomass burning ($\Delta XCH_4 > 0, \Delta CO \gg 0$).

---

## 4. Administrative Boundaries Schema

All spatial analyses, district-level zonal statistics, and hotspot attribution joins enforce a **compound primary key**:

$$\mathbf{CompoundKey} = \mathbf{ST\_CODE} + \text{"\_"} + \mathbf{DT\_CODE}$$

### Mandatory Boundary Table Schema:
| Column Name | Data Type | Example Value | Description |
|:---|:---:|:---|:---|
| `ST_CODE` | String (2-digit) | `"10"` | Census 2011 State Identification Code |
| `ST_NAME` | String | `"BIHAR"` | Standardized uppercase state name |
| `DT_CODE` | String (2-digit) | `"05"` | Census 2011 District Identification Code |
| `DT_NAME` | String | `"PATNA"` | Standardized uppercase district name |
| `COMP_KEY` | String | `"10_05"` | **Compound Primary Key** (Mandatory join field) |
| `geometry` | Polygon / MultiPolygon | `...` | WGS 84 geometry (`EPSG:4326`) |
