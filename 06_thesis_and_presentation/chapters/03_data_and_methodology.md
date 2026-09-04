# Chapter 3: Data & Methodology

## 3.1 Datasets and Ingestion Pipeline
- **Sentinel-5P TROPOMI L3 XCH4**: 2020-01 to 2025-12, filtered at $qa\_value \ge 0.5$ in Google Earth Engine prior to reduction.
- **Sentinel-5P NO2 & CO**: Tropospheric $NO_2$ ($qa\_value \ge 0.75$) and total column $CO$ ($qa\_value \ge 0.50$).
- **ECMWF ERA5-Land Reanalysis**: 10m $u/v$ wind components, total precipitation, and boundary layer height.
- **NOAA GDAS1**: 3D atmospheric meteorological fields ($1^\circ \times 1^\circ$) driving HYSPLIT backward trajectories.
- **Auxiliary & Administrative Data**: Global Energy Monitor (GEM) Coal Mine Tracker, ESA WorldCover 10m, Census 2011 administrative boundaries.

## 3.2 Fixed Seasonal Framework
| Season | Months Included | Meteorological Characteristics |
|:---|:---:|:---|
| **Winter** | Dec, Jan, Feb | Stable boundary layer, surface inversions, shallow mixing depth |
| **PreMonsoon** | Mar, Apr, May | High convective boundary layer, intense solar insolation |
| **Monsoon** | Jun, Jul, Aug, Sep | Cloud-induced observation gap, heavy precipitation, peak paddy flooding |
| **PostMonsoon** | Oct, Nov | Post-harvest paddy residue burning, decreasing boundary layer height |

## 3.3 Compound-Key Attribution Methodology
To prevent Cartesian join errors inherent in duplicate district names, all spatial joins enforce a compound primary key:
$$\mathbf{COMP\_KEY} = \mathbf{ST\_CODE} + \text{"\_"} + \mathbf{DT\_CODE}$$
Row count validation assertions are evaluated immediately post-join.

## 3.4 Trajectory Modeling & Source Apportionment
72-hour backward trajectories are computed using NOAA HYSPLIT at 500m, 1000m, and 1500m AGL. Trajectory endpoints are converted into Potential Source Contribution Function (PSCF) probability surfaces:
$$PSCF_{ij} = \frac{m_{ij}}{n_{ij}} \times W(n_{ij})$$
where $W(n_{ij})$ is an empirical weighting function accounting for small grid cell sample counts.
