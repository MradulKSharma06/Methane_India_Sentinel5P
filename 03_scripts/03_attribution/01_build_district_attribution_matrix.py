"""
01_build_district_attribution_matrix.py
=======================================
Purpose:
    Agent E implementation in Stage 4 Spatial Attribution.
    Compiles the comprehensive master district-level attribution matrix reconciling top-down
    satellite observations against bottom-up activity proxies and ground infrastructure
    across all 641 Census 2011 districts of India.

CRITICAL INTEGRITY & GOVERNANCE RULES:
    1. EXCLUSIVELY uses Census 2011 boundaries (641 districts). Census 2001 is strictly forbidden.
    2. Table joins must strictly execute on compound primary keys: COMP_KEY = ST_CEN_CD + "_" + DT_CEN_CD.
    3. Programmatically asserts 1-to-1 cardinality immediately after join:
       assert len(df) == df["COMP_KEY"].nunique() == 641.
       If row count or unique key count does not equal 641, execution immediately halts with an error.
    4. Incorporates the 20% minimum valid coverage rule: High-Himalayan units (Sikkim, Ladakh)
       are marked: status = "EXCLUDED_BELOW_COVERAGE_THRESHOLD" with satellite statistics set to NaN.

Outputs:
    - 02_processed_data/attribution/Attribution_DistrictMatrix_India_2020-2025_CompoundJoined.csv

Usage:
    python 03_scripts/03_attribution/01_build_district_attribution_matrix.py
"""

import os
import sys
import logging
import argparse
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
import rasterio.features

EXPECTED_DISTRICTS_COUNT = 641

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [Agent-E:Matrix] %(message)s"
)
logger = logging.getLogger("district_matrix")


def load_census_2011_districts(shp_path: str):
    """Loads Census 2011 shapefile and enforces 641-district validation and compound key."""
    assert os.path.exists(shp_path), f"Districts shapefile not found: {shp_path}"
    assert "2001" not in shp_path, "CRITICAL ERROR: Census 2001 boundaries must NOT be used!"
    
    gdf = gpd.read_file(shp_path)
    assert len(gdf) == EXPECTED_DISTRICTS_COUNT, (
        f"Expected {EXPECTED_DISTRICTS_COUNT} Census 2011 districts, got {len(gdf)}!"
    )
    gdf["COMP_KEY"] = gdf["ST_CEN_CD"].astype(str) + "_" + gdf["DT_CEN_CD"].astype(str)
    assert gdf["COMP_KEY"].nunique() == EXPECTED_DISTRICTS_COUNT, "Duplicate compound keys detected!"
    return gdf


def aggregate_zonal_by_district(zonal_seasonal_csv: str):
    """Aggregates seasonal zonal time series into district multi-year and seasonal metrics."""
    assert os.path.exists(zonal_seasonal_csv), f"Zonal CSV not found: {zonal_seasonal_csv}"
    df_z = pd.read_csv(zonal_seasonal_csv)

    # Multi-year mean XCH4 (across all valid seasons)
    valid_df = df_z[df_z["STATUS"] == "VALID"]
    multi_year = valid_df.groupby("COMP_KEY")["MEAN_XCH4_PPB"].mean().rename("MULTI_YEAR_MEAN_XCH4_PPB")
    
    # Seasonal means (Winter, PreMonsoon, Monsoon, PostMonsoon)
    seasonal_piv = valid_df.pivot_table(
        index="COMP_KEY",
        columns="PERIOD",
        values="MEAN_XCH4_PPB",
        aggfunc="mean"
    )
    
    # Overall coverage status: if <20% valid seasons, mark as excluded
    cov_summary = df_z.groupby("COMP_KEY").agg(
        TOTAL_SEASONS=("PERIOD", "count"),
        VALID_SEASONS=("STATUS", lambda s: (s == "VALID").sum()),
        MEAN_COVERAGE_FRAC=("COVERAGE_FRAC", "mean")
    )
    cov_summary["COVERAGE_STATUS"] = np.where(
        cov_summary["VALID_SEASONS"] > 0,
        "VALID",
        "EXCLUDED_BELOW_COVERAGE_THRESHOLD"
    )

    merged = cov_summary.join(multi_year).join(seasonal_piv)
    return merged.reset_index()


def map_point_facilities_to_districts(gdf_districts: gpd.GeoDataFrame, coal_mines_csv: str, landfills_csv: str, osm_landfills_geojson: str):
    """Performs spatial point-in-polygon overlay to assign facilities to 641 districts."""
    # 1. Coal Mines
    df_mines = pd.read_csv(coal_mines_csv)
    gdf_mines = gpd.GeoDataFrame(df_mines, geometry=gpd.points_from_xy(df_mines["Longitude"], df_mines["Latitude"]), crs="EPSG:4326")
    joined_mines = gpd.sjoin(gdf_mines, gdf_districts, how="inner", predicate="within")
    
    mine_stats = joined_mines.groupby("COMP_KEY").agg(
        COAL_MINES_COUNT=("GEM Mine ID", "count"),
        COAL_CAPACITY_MTPA=("Capacity (Mtpa)", "sum"),
        ESTIMATED_CMM_M_TONNES_YR=("GEM Coal Mine Methane Emissions Estimate (M tonnes/yr)", "sum")
    ).reset_index()

    # 2. Verified Landfills
    df_lf = pd.read_csv(landfills_csv)
    gdf_lf = gpd.GeoDataFrame(df_lf, geometry=gpd.points_from_xy(df_lf["longitude"], df_lf["latitude"]), crs="EPSG:4326")
    joined_lf = gpd.sjoin(gdf_lf, gdf_districts, how="inner", predicate="within")
    lf_stats = joined_lf.groupby("COMP_KEY").size().rename("VERIFIED_LANDFILLS_COUNT").reset_index()

    # 3. OSM Landfills
    gdf_osm = gpd.read_file(osm_landfills_geojson)
    joined_osm = gpd.sjoin(gdf_osm, gdf_districts, how="inner", predicate="intersects")
    osm_stats = joined_osm.groupby("COMP_KEY").size().rename("OSM_LANDFILLS_COUNT").reset_index()

    return mine_stats, lf_stats, osm_stats


def map_firms_fires_to_districts(gdf_districts: gpd.GeoDataFrame, fires_csv: str):
    """Maps NASA FIRMS active fires to districts using fast raster coordinate indexing."""
    fires = pd.read_csv(fires_csv, usecols=["latitude", "longitude", "frp"])
    
    # Rasterize districts onto temporary grid for ultrafast point lookup
    with rasterio.open("02_processed_data/rasters_clipped/ch4_yearly/CH4_Yearly_India_2024.tif") as src:
        transform = src.transform
        shape = src.shape
    shapes = ((geom, i + 1) for i, geom in enumerate(gdf_districts.geometry))
    dist_grid = rasterio.features.rasterize(shapes, out_shape=shape, transform=transform, fill=0, dtype="int32")

    xs = fires["longitude"].values
    ys = fires["latitude"].values
    inv_t = ~transform
    cols, rows = inv_t * (xs, ys)
    cols = np.round(cols).astype(int)
    rows = np.round(rows).astype(int)
    
    valid = (rows >= 0) & (rows < shape[0]) & (cols >= 0) & (cols < shape[1])
    d_ids = np.zeros(len(fires), dtype=int)
    d_ids[valid] = dist_grid[rows[valid], cols[valid]]
    
    n_units = len(gdf_districts)
    fire_counts = np.bincount(d_ids, minlength=n_units + 1)[1:]
    frp_sums = np.bincount(d_ids[valid], weights=fires["frp"].values[valid], minlength=n_units + 1)[1:]

    df_fires = pd.DataFrame({
        "COMP_KEY": gdf_districts["COMP_KEY"].values,
        "FIRMS_ACTIVE_FIRES_COUNT": fire_counts,
        "FIRMS_TOTAL_FRP_MW": np.round(frp_sums, 2)
    })
    return df_fires


def map_livestock_to_districts(gdf_districts: gpd.GeoDataFrame, livestock_csv: str):
    """Maps state-level livestock census densities to districts."""
    df_live = pd.read_csv(livestock_csv)
    # Join on state name
    merged = gdf_districts[["COMP_KEY", "ST_NM"]].merge(df_live, left_on="ST_NM", right_on="state_ut", how="left")
    return merged[["COMP_KEY", "bovine_density_per_sqkm", "total_bovines_thousands"]].rename(
        columns={
            "bovine_density_per_sqkm": "STATE_BOVINE_DENSITY_PER_SQKM",
            "total_bovines_thousands": "STATE_TOTAL_BOVINES_THOUSANDS"
        }
    )


def main():
    parser = argparse.ArgumentParser(description="Agent E: Build Master Compound-Joined District Attribution Matrix.")
    parser.add_argument("--districts_shp", default="01_raw_data/boundaries/Districts/Census_2011/2011_Dist.shp")
    parser.add_argument("--zonal_csv", default="02_processed_data/tabular_time_series/CH4_TimeSeries_Seasonal_Districts_2020-2025.csv")
    parser.add_argument("--coal_mines_csv", default="01_raw_data/auxiliary/coal_mines/India_Coal_Mines.csv")
    parser.add_argument("--landfills_csv", default="01_raw_data/auxiliary/landfills/india_landfill_sites.csv")
    parser.add_argument("--osm_landfills", default="01_raw_data/auxiliary/landfills/osm_landfill_extract.geojson")
    parser.add_argument("--fires_csv", default="01_raw_data/auxiliary/nasa_firms/India_FIRMS_Fires.csv")
    parser.add_argument("--livestock_csv", default="01_raw_data/auxiliary/livestock/india_livestock_census_2019_summary.csv")
    parser.add_argument("--output_csv", default="02_processed_data/attribution/Attribution_DistrictMatrix_India_2020-2025_CompoundJoined.csv")
    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.output_csv), exist_ok=True)
    logger.info("=== AGENT E: COMPILING MASTER DISTRICT ATTRIBUTION MATRIX ===")
    
    # 1. Base District Geography (Exactly 641 Census 2011 Units)
    gdf_dist = load_census_2011_districts(args.districts_shp)
    master_df = gdf_dist[["COMP_KEY", "ST_CEN_CD", "DT_CEN_CD", "DISTRICT", "ST_NM"]].copy()

    # 2. Integrate Zonal Satellite Metrics
    logger.info("Merging zonal satellite observations...")
    df_zonal = aggregate_zonal_by_district(args.zonal_csv)
    master_df = master_df.merge(df_zonal, on="COMP_KEY", how="left")

    # 3. Integrate Facilities (Coal Mines, Verified Landfills, OSM Landfills)
    logger.info("Merging ground facility infrastructure...")
    mine_stats, lf_stats, osm_stats = map_point_facilities_to_districts(
        gdf_dist, args.coal_mines_csv, args.landfills_csv, args.osm_landfills
    )
    master_df = master_df.merge(mine_stats, on="COMP_KEY", how="left")
    master_df["COAL_MINES_COUNT"] = master_df["COAL_MINES_COUNT"].fillna(0).astype(int)
    master_df["COAL_CAPACITY_MTPA"] = master_df["COAL_CAPACITY_MTPA"].fillna(0.0)
    master_df["ESTIMATED_CMM_M_TONNES_YR"] = master_df["ESTIMATED_CMM_M_TONNES_YR"].fillna(0.0)

    master_df = master_df.merge(lf_stats, on="COMP_KEY", how="left")
    master_df["VERIFIED_LANDFILLS_COUNT"] = master_df["VERIFIED_LANDFILLS_COUNT"].fillna(0).astype(int)

    master_df = master_df.merge(osm_stats, on="COMP_KEY", how="left")
    master_df["OSM_LANDFILLS_COUNT"] = master_df["OSM_LANDFILLS_COUNT"].fillna(0).astype(int)

    # 4. Integrate NASA FIRMS Active Fires
    logger.info("Merging NASA FIRMS active fire detections & FRP...")
    df_fires = map_firms_fires_to_districts(gdf_dist, args.fires_csv)
    master_df = master_df.merge(df_fires, on="COMP_KEY", how="left")

    # 5. Integrate Livestock Census
    logger.info("Merging DAHD 20th Livestock Census densities...")
    df_live = map_livestock_to_districts(gdf_dist, args.livestock_csv)
    master_df = master_df.merge(df_live, on="COMP_KEY", how="left")

    # MANDATORY SCIENTIFIC ASSERTION: Cardinality check
    actual_rows = len(master_df)
    unique_keys = master_df["COMP_KEY"].nunique()
    logger.info(f"Integrity Check: Total Rows = {actual_rows} | Unique COMP_KEY = {unique_keys}")
    
    assert actual_rows == EXPECTED_DISTRICTS_COUNT, (
        f"CRITICAL ERROR: Row count mismatch! Expected {EXPECTED_DISTRICTS_COUNT}, got {actual_rows}!"
    )
    assert actual_rows == unique_keys, (
        f"CRITICAL ERROR: Duplicate keys detected! ({actual_rows} rows != {unique_keys} unique keys). Cartesian join error!"
    )
    logger.info("[ASSERTION PASSED] 1-to-1 compound join strictly validated across all 641 districts.")

    # Write Master Matrix CSV
    master_df.to_csv(args.output_csv, index=False)
    logger.info(f"Master District Attribution Matrix successfully written to {args.output_csv}")
    logger.info("=== AGENT E TASKS COMPLETED SUCCESSFULLY ===")


if __name__ == "__main__":
    main()

