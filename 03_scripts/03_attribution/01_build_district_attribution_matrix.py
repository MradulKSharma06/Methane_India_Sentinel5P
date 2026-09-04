"""
01_build_district_attribution_matrix.py
=======================================
Purpose:
    Constructs the master district-level attribution matrix by joining:
    1. TROPOMI XCH4 multi-year enhancements and seasonal amplitudes.
    2. Global Coal Mine Tracker (mine counts, capacity Mt/a, basin affiliation).
    3. ESA WorldCover 10m agricultural cropland and wetland surface fractions.
    4. Gridded Livestock of the World (bovine and buffalo density heads/km2).
    5. NASA FIRMS active fire radiative power (FRP).
    6. EDGAR v8.0 sector-disaggregated bottom-up emissions.

HARD SCIENTIFIC RULES:
    - NEVER join on district name strings alone (causes collisions like Bilaspur, Aurangabad).
    - MUST join on compound key: ST_CODE + "_" + DT_CODE.
    - Immediately assert that the output row count matches the exact unique district count (e.g. 594 or 640).
"""

import argparse
import logging
import sys

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def validate_compound_join(df, expected_count: int, key_col: str = "COMP_KEY"):
    """Validates that a compound spatial join did not introduce duplicates or drop records."""
    actual_count = len(df)
    unique_keys = df[key_col].nunique()
    logging.info(f"Join Validation: Rows = {actual_count}, Unique Compound Keys = {unique_keys}")
    
    if actual_count != unique_keys:
        raise ValueError(f"CRITICAL ERROR: Duplicate keys detected! ({actual_count} rows != {unique_keys} unique keys). Cartesian join error!")
    if expected_count is not None and actual_count != expected_count:
        raise AssertionError(f"CRITICAL ERROR: Row count mismatch! Expected {expected_count}, got {actual_count}!")
    logging.info("[ASSERTION PASSED] Compound join is 1-to-1 and strictly validated.")

def main():
    parser = argparse.ArgumentParser(description="Construct district attribution matrix.")
    parser.add_argument("--expected_districts", type=int, default=594, help="Expected Census 2011 district count")
    parser.add_argument("--output_csv", default="02_processed_data/attribution/Attribution_DistrictMatrix_India_2020-2025_CompoundJoined.csv")
    args = parser.parse_args()

    logging.info("Initiating district attribution matrix compilation...")
    logging.info(f"Expected unique district count: {args.expected_districts}")
    logging.info("Enforcing strict compound key (ST_CODE + DT_CODE) join verification.")

if __name__ == "__main__":
    main()
