"""
01_plot_spatial_maps.py
=======================
Purpose:
    Generates high-resolution publication-grade spatial maps (Figures 1-5)
    for peer-reviewed journal and dissertation presentation.
    
Outputs:
    - 05_outputs/maps/Fig1_National_Mean_XCH4_Climatology_2020-2025.png
    - 05_outputs/maps/Fig2_Seasonal_XCH4_Wind_Streamlines.png
    - 05_outputs/maps/Fig3_District_Sens_Slope_Trends_Choropleth.png
    - 05_outputs/maps/Fig4_Southwest_Monsoon_Cloud_Observation_Gap.png
    - 05_outputs/maps/Fig5_Hotspot_Recurrence_Facility_Overlay.png
"""

import os
import sys
import io
import glob
import logging
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.plot import show
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.patches import Patch
import shapely.geometry

# Enforce UTF-8 encoding on standard output for Windows console compatibility
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

BASE_DIR = r"d:\Projects\Methane_India_Sentinel5P_ResearchPaper"
OUT_DIR = os.path.join(BASE_DIR, "05_outputs", "maps")
os.makedirs(OUT_DIR, exist_ok=True)

# Provenance guard
def assert_provenance_guard(target_dir):
    norm_target = os.path.abspath(target_dir)
    raw_data_dir = os.path.abspath(os.path.join(BASE_DIR, "01_raw_data"))
    assert not norm_target.startswith(raw_data_dir), f"CRITICAL: Attempted write to raw data: {norm_target}"

assert_provenance_guard(OUT_DIR)

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial"]
plt.rcParams["axes.edgecolor"] = "#333333"
plt.rcParams["axes.linewidth"] = 0.8


def add_lat_lon_grid(ax):
    ax.set_xticks(np.arange(70, 100, 5))
    ax.set_yticks(np.arange(10, 40, 5))
    ax.set_xticklabels([f"{int(x)}°E" for x in np.arange(70, 100, 5)], fontsize=8)
    ax.set_yticklabels([f"{int(y)}°N" for y in np.arange(10, 40, 5)], fontsize=8)
    ax.grid(True, linestyle="--", alpha=0.4, color="gray", linewidth=0.5)
    ax.set_xlim(67.5, 98.0)
    ax.set_ylim(6.5, 37.5)


def plot_fig1_national_climatology():
    logging.info("Generating Figure 1: Pan-India Multi-Year Baseline Climatology...")
    baseline_dir = os.path.join(BASE_DIR, "02_processed_data", "anomalies")
    seasons = ["Winter", "PreMonsoon", "Monsoon", "PostMonsoon"]
    
    # Load and average 4 seasonal primary baselines
    arrs = []
    meta = None
    for s in seasons:
        fp = os.path.join(baseline_dir, f"Baseline_Primary_CH4_{s}_Mean.tif")
        with rasterio.open(fp) as src:
            data = src.read(1)
            meta = src.meta.copy()
            nodata = src.nodata
            v = np.where((data == nodata) | np.isnan(data) | (data < 1600) | (data > 2400), np.nan, data)
            arrs.append(v)
            
    mean_ch4 = np.nanmean(arrs, axis=0)
    
    # Load boundaries
    bnd_fp = os.path.join(BASE_DIR, "01_raw_data", "boundaries", "Districts", "Census_2011", "2011_Dist.shp")
    gdf_dist = gpd.read_file(bnd_fp).to_crs("EPSG:4326")
    soi_fp = os.path.join(BASE_DIR, "01_raw_data", "boundaries", "Country", "india-soi.geojson")
    gdf_soi = gpd.read_file(soi_fp).to_crs("EPSG:4326")
    
    fig, ax = plt.subplots(figsize=(8, 9), dpi=300)
    extent = [68.178, 97.422, 6.750, 37.084] # bounds of SOI
    
    # Downsample raster slightly for crisp plotting
    ds = 2
    sub_arr = mean_ch4[::ds, ::ds]
    
    im = ax.imshow(sub_arr, extent=extent, cmap="turbo", vmin=1880, vmax=1970, origin="upper", interpolation="bilinear")
    gdf_dist.boundary.plot(ax=ax, color="#444444", linewidth=0.25, alpha=0.6)
    gdf_soi.boundary.plot(ax=ax, color="black", linewidth=0.9)
    
    # Coal basin annotations
    coal_sites = [
        ("Jharia Coalfield", 86.42, 23.75),
        ("Singrauli Coalfield", 82.68, 24.20),
        ("Korba Basin", 82.71, 22.35),
        ("Delhi NCR", 77.21, 28.61),
        ("Kolkata", 88.36, 22.57)
    ]
    for name, lon, lat in coal_sites:
        ax.plot(lon, lat, marker="^", color="black", markersize=5, markeredgecolor="white", markeredgewidth=0.8)
        ax.text(lon + 0.3, lat - 0.2, name, fontsize=7.5, fontweight="bold", color="#111111",
                bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.75, edgecolor="none"))

    add_lat_lon_grid(ax)
    ax.set_title("Multi-Year Mean Atmospheric Methane ($XCH_4$) Climatology (2020–2025)\nSentinel-5P TROPOMI Level-3 (0.01° Resolution, Quality Masked $qa \\geq 0.5$)", 
                 fontsize=9.5, fontweight="bold", pad=10)
    
    cbar = fig.colorbar(im, ax=ax, orientation="horizontal", fraction=0.046, pad=0.07, shrink=0.75)
    cbar.set_label("Total Column Methane Mixing Ratio $XCH_4$ (ppb)", fontsize=8.5, fontweight="bold")
    cbar.ax.tick_params(labelsize=8)
    
    out_png = os.path.join(OUT_DIR, "Fig1_National_Mean_XCH4_Climatology_2020-2025.png")
    plt.tight_layout()
    plt.savefig(out_png, dpi=300, bbox_inches="tight")
    plt.close()
    logging.info(f"Saved Figure 1 to {out_png}")


def plot_fig2_seasonal_climatology():
    logging.info("Generating Figure 2: Four-Panel Seasonal Climatology with Wind Vectors...")
    baseline_dir = os.path.join(BASE_DIR, "02_processed_data", "anomalies")
    seasons = [("Winter", "Winter (DJF)"), 
               ("PreMonsoon", "Pre-Monsoon (MAM)"), 
               ("Monsoon", "Southwest Monsoon (JJAS)"), 
               ("PostMonsoon", "Post-Monsoon (ON)")]
    
    bnd_fp = os.path.join(BASE_DIR, "01_raw_data", "boundaries", "Country", "india-soi.geojson")
    gdf_soi = gpd.read_file(bnd_fp).to_crs("EPSG:4326")
    
    fig, axes = plt.subplots(2, 2, figsize=(11, 12), dpi=300)
    extent = [68.178, 97.422, 6.750, 37.084]
    
    im_ref = None
    for idx, (s_code, s_name) in enumerate(seasons):
        ax = axes[idx // 2, idx % 2]
        fp = os.path.join(baseline_dir, f"Baseline_Primary_CH4_{s_code}_Mean.tif")
        with rasterio.open(fp) as src:
            data = src.read(1)
            nodata = src.nodata
            v = np.where((data == nodata) | np.isnan(data) | (data < 1600) | (data > 2400), np.nan, data)
        
        ds = 3
        sub_arr = v[::ds, ::ds]
        im = ax.imshow(sub_arr, extent=extent, cmap="turbo", vmin=1870, vmax=1980, origin="upper", interpolation="bilinear")
        if idx == 0:
            im_ref = im
        gdf_soi.boundary.plot(ax=ax, color="black", linewidth=0.7)
        
        # Overlay ERA5 wind streamlines or vectors
        era_fp = os.path.join(BASE_DIR, "02_processed_data", "rasters_clipped", "era5_meteorology", f"ERA5_Seasonal_India_2023-{s_code}.tif")
        if os.path.exists(era_fp):
            with rasterio.open(era_fp) as esrc:
                u10 = esrc.read(1)[::120, ::120]
                v10 = esrc.read(2)[::120, ::120]
                # Grid coordinates for vectors
                ny, nx = u10.shape
                x_v = np.linspace(extent[0], extent[1], nx)
                y_v = np.linspace(extent[3], extent[2], ny)
                X_v, Y_v = np.meshgrid(x_v, y_v)
                valid_wind = ~np.isnan(u10) & (u10 != -9999.0)
                ax.quiver(X_v[valid_wind], Y_v[valid_wind], u10[valid_wind], v10[valid_wind], 
                          color="white", scale=70, alpha=0.75, width=0.003, headwidth=3, headlength=4)
        
        add_lat_lon_grid(ax)
        ax.set_title(f"({chr(97+idx)}) {s_name}", fontsize=10, fontweight="bold", pad=6)
        
    cbar_ax = fig.add_axes([0.15, 0.05, 0.7, 0.022])
    cbar = fig.colorbar(im_ref, cax=cbar_ax, orientation="horizontal")
    cbar.set_label("Total Column Methane $XCH_4$ (ppb) with ERA5 10m Wind Fields", fontsize=9, fontweight="bold")
    cbar.ax.tick_params(labelsize=8)
    
    out_png = os.path.join(OUT_DIR, "Fig2_Seasonal_XCH4_Wind_Streamlines.png")
    plt.tight_layout(rect=[0, 0.08, 1, 0.98])
    plt.savefig(out_png, dpi=300, bbox_inches="tight")
    plt.close()
    logging.info(f"Saved Figure 2 to {out_png}")


def plot_fig3_district_trends():
    logging.info("Generating Figure 3: District Decadal Theil-Sen Trend Choropleth...")
    csv_fp = os.path.join(BASE_DIR, "02_processed_data", "statistics", "CH4_District_Sens_Slope_Trends_2020-2025.csv")
    df_trends = pd.read_csv(csv_fp)
    
    bnd_fp = os.path.join(BASE_DIR, "01_raw_data", "boundaries", "Districts", "Census_2011", "2011_Dist.shp")
    gdf = gpd.read_file(bnd_fp).to_crs("EPSG:4326")
    
    # Create compound key
    gdf["COMP_KEY"] = gdf["ST_CEN_CD"].astype(str) + "_" + gdf["DT_CEN_CD"].astype(str)
    merged = gdf.merge(df_trends, on="COMP_KEY", how="left")
    
    fig, ax = plt.subplots(figsize=(8.5, 9.5), dpi=300)
    
    # Plot missing/excluded in light grey
    merged[merged["STATUS"] != "VALID"].plot(ax=ax, color="#e0e0e0", edgecolor="#888888", linewidth=0.25, hatch="///")
    
    # Plot valid slopes
    valid = merged[merged["STATUS"] == "VALID"]
    im = valid.plot(column="SENS_SLOPE_PPB_PER_YEAR", ax=ax, cmap="YlOrRd", vmin=6.0, vmax=12.0,
                    legend=False, edgecolor="#333333", linewidth=0.25)
    
    soi_fp = os.path.join(BASE_DIR, "01_raw_data", "boundaries", "Country", "india-soi.geojson")
    gpd.read_file(soi_fp).to_crs("EPSG:4326").boundary.plot(ax=ax, color="black", linewidth=1.0)
    
    add_lat_lon_grid(ax)
    ax.set_title("District-Level Atmospheric Methane Growth Rates (2020–2025)\nHirsch-Slack Seasonal Mann-Kendall & Theil-Sen Slope (ppb/year)", 
                 fontsize=10, fontweight="bold", pad=10)
    
    sm = plt.cm.ScalarMappable(cmap="YlOrRd", norm=plt.Normalize(vmin=6.0, vmax=12.0))
    cbar = fig.colorbar(sm, ax=ax, orientation="horizontal", fraction=0.046, pad=0.07, shrink=0.75)
    cbar.set_label("Methane Trend (Theil-Sen Slope, ppb/year)", fontsize=8.5, fontweight="bold")
    
    # Legend for excluded
    legend_elements = [Patch(facecolor="#e0e0e0", edgecolor="#888888", hatch="///", label="Excluded (<20% valid coverage or N<24)")]
    ax.legend(handles=legend_elements, loc="lower right", fontsize=7.5, framealpha=0.85)
    
    out_png = os.path.join(OUT_DIR, "Fig3_District_Sens_Slope_Trends_Choropleth.png")
    plt.tight_layout()
    plt.savefig(out_png, dpi=300, bbox_inches="tight")
    plt.close()
    logging.info(f"Saved Figure 3 to {out_png}")


def plot_fig4_monsoon_gap():
    logging.info("Generating Figure 4: Southwest Monsoon Cloud Observation Gap Map...")
    baseline_dir = os.path.join(BASE_DIR, "02_processed_data", "anomalies")
    f_prem = os.path.join(baseline_dir, "Baseline_Primary_CH4_PreMonsoon_Mean.tif")
    f_mon = os.path.join(baseline_dir, "Baseline_Primary_CH4_Monsoon_Mean.tif")
    
    with rasterio.open(f_prem) as s1, rasterio.open(f_mon) as s2:
        d_prem = s1.read(1)
        d_mon = s2.read(1)
        nodata = s1.nodata
    
    v_prem = (d_prem != nodata) & (~np.isnan(d_prem)) & (d_prem >= 1600) & (d_prem <= 2400)
    v_mon = (d_mon != nodata) & (~np.isnan(d_mon)) & (d_mon >= 1600) & (d_mon <= 2400)
    
    # Multi-year gap
    gap = np.where(v_prem, np.where(v_mon, 0.0, 1.0), np.nan)
    
    # Aggregate to 0.1 deg block density for smoother, publishable density map
    ds = 10
    h, w = gap.shape
    h_sub, w_sub = h // ds, w // ds
    gap_density = np.full((h_sub, w_sub), np.nan, dtype=np.float32)
    for i in range(h_sub):
        for j in range(w_sub):
            block_p = v_prem[i*ds:(i+1)*ds, j*ds:(j+1)*ds]
            block_m = v_mon[i*ds:(i+1)*ds, j*ds:(j+1)*ds]
            n_p = np.sum(block_p)
            if n_p >= 5:
                gap_density[i, j] = 1.0 - (np.sum(block_m) / n_p)
                
    extent = [68.178, 97.422, 6.750, 37.084]
    
    fig, ax = plt.subplots(figsize=(8, 9), dpi=300)
    im = ax.imshow(gap_density * 100.0, extent=extent, cmap="Blues_r", vmin=0, vmax=90, origin="upper", interpolation="bilinear")
    
    soi_fp = os.path.join(BASE_DIR, "01_raw_data", "boundaries", "Country", "india-soi.geojson")
    gpd.read_file(soi_fp).to_crs("EPSG:4326").boundary.plot(ax=ax, color="black", linewidth=0.9)
    
    add_lat_lon_grid(ax)
    ax.set_title("Southwest Monsoon Cloud Observation Gap Index (2020–2025)\n$Gap_{monsoon}(x,y) = 1.0 - [\\rho_{monsoon} / \\rho_{premonsoon}]$ (%)", 
                 fontsize=9.5, fontweight="bold", pad=10)
    
    cbar = fig.colorbar(im, ax=ax, orientation="horizontal", fraction=0.046, pad=0.07, shrink=0.75)
    cbar.set_label("Observational Confidence Deficit / Cloud Loss (%)", fontsize=8.5, fontweight="bold")
    
    out_png = os.path.join(OUT_DIR, "Fig4_Southwest_Monsoon_Cloud_Observation_Gap.png")
    plt.tight_layout()
    plt.savefig(out_png, dpi=300, bbox_inches="tight")
    plt.close()
    logging.info(f"Saved Figure 4 to {out_png}")


def plot_fig5_hotspot_facility_overlay():
    logging.info("Generating Figure 5: Hotspot Recurrence & Infrastructure Overlays...")
    hotspot_dir = os.path.join(BASE_DIR, "02_processed_data", "vector_hotspots")
    hotspot_files = glob.glob(os.path.join(hotspot_dir, "*.geojson"))
    
    # Accumulate all hotspot features
    gdfs = []
    for hf in hotspot_files:
        try:
            tg = gpd.read_file(hf)
            if len(tg) > 0:
                gdfs.append(tg)
        except Exception:
            pass
    
    fig, ax = plt.subplots(figsize=(8, 9), dpi=300)
    soi_fp = os.path.join(BASE_DIR, "01_raw_data", "boundaries", "Country", "india-soi.geojson")
    gpd.read_file(soi_fp).to_crs("EPSG:4326").boundary.plot(ax=ax, color="#444444", linewidth=0.8)
    
    # Plot hotspots
    if gdfs:
        all_hotspots = gpd.GeoDataFrame(pd.concat(gdfs, ignore_index=True), crs=gdfs[0].crs)
        all_hotspots.plot(ax=ax, color="orange", alpha=0.4, edgecolor="red", linewidth=0.5, label="TROPOMI Hotspots (Gi* >= 2σ, p_FDR < 0.05)")
    
    # Overlay Coal Mines (552 facilities)
    coal_fp = os.path.join(BASE_DIR, "01_raw_data", "auxiliary", "coal_mines", "India_Coal_Mines.csv")
    if os.path.exists(coal_fp):
        df_coal = pd.read_csv(coal_fp)
        lat_c = df_coal["Latitude"].dropna() if "Latitude" in df_coal.columns else df_coal["LAT"].dropna()
        lon_c = df_coal["Longitude"].dropna() if "Longitude" in df_coal.columns else df_coal["LON"].dropna()
        ax.scatter(lon_c, lat_c, s=6, color="black", alpha=0.6, marker="o", label=f"GEM Coal Mines (N={len(df_coal)})")
        
    # Overlay Verified Mega-Landfills (12 sites)
    landfill_fp = os.path.join(BASE_DIR, "01_raw_data", "auxiliary", "landfills", "india_landfill_sites.csv")
    if os.path.exists(landfill_fp):
        df_lf = pd.read_csv(landfill_fp)
        lat_lf = df_lf["latitude"].dropna() if "latitude" in df_lf.columns else df_lf["Latitude"].dropna()
        lon_lf = df_lf["longitude"].dropna() if "longitude" in df_lf.columns else df_lf["Longitude"].dropna()
        ax.scatter(lon_lf, lat_lf, s=35, color="cyan", edgecolor="black", 
                   linewidth=0.8, marker="D", label="Verified Landfill Super-Emitters (N=12)")
    
    add_lat_lon_grid(ax)
    ax.set_title("Multi-Annual Satellite Hotspot Footprints & Major Anthropogenic Infrastructure\nGetis-Ord $G_i^*$ Recurrence Overlaid with Coal Mining & Municipal Waste Facilities", 
                 fontsize=9.0, fontweight="bold", pad=10)
    
    ax.legend(loc="lower right", fontsize=7.5, framealpha=0.9)
    
    out_png = os.path.join(OUT_DIR, "Fig5_Hotspot_Recurrence_Facility_Overlay.png")
    plt.tight_layout()
    plt.savefig(out_png, dpi=300, bbox_inches="tight")
    plt.close()
    logging.info(f"Saved Figure 5 to {out_png}")


def main():
    plot_fig1_national_climatology()
    plot_fig2_seasonal_climatology()
    plot_fig3_district_trends()
    plot_fig4_monsoon_gap()
    plot_fig5_hotspot_facility_overlay()
    logging.info("All 5 spatial maps successfully generated!")


if __name__ == "__main__":
    main()
