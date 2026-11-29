"""
02_extract_edgar_sectors.py
===========================
Purpose:
    Agent D component in Stage 4 Spatial Attribution.
    Disaggregates EDGAR v8.0 bottom-up gridded methane inventory across India
    into five target IPCC sub-sectors:
    - IPCC 1B1: Solid fuels fugitive venting (Coal mining, handling)
    - IPCC 1A1: Energy industries (Thermal power combustion)
    - IPCC 4A (3.A.1 + 3.A.2): Enteric fermentation & manure management (Domestic ruminants)
    - IPCC 4C (3.C.7): Rice cultivation (Anaerobic flooded paddies)
    - IPCC 6A (4.A + 4.B): Solid waste disposal on land (Municipal landfills, dumpsites)
    - Additional: 3.C.1 (Biomass burning / crop residue fires) and 1.B.2 (Oil & natural gas)

Outputs:
    - 02_processed_data/attribution/EDGAR_Sectoral_Emissions_India_2020-2024.csv
    - 02_processed_data/attribution/EDGAR_Sectoral_Summary.json

Usage:
    python 03_scripts/03_attribution/02_extract_edgar_sectors.py
"""

import os
import sys
import json
import logging
import argparse
import pandas as pd
import numpy as np

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [Agent-D:EDGAR] %(message)s"
)
logger = logging.getLogger("extract_edgar")

YEARS = [f"Y_{yr}" for yr in range(2020, 2025)]

SECTOR_MAPPING = {
    "IPCC_1B1_Coal": ["1.B.1"],
    "IPCC_1A1_Energy": ["1.A.1.a", "1.A.1.bc"],
    "IPCC_4A_Livestock": ["3.A.1", "3.A.2"],
    "IPCC_4C_Rice": ["3.C.7"],
    "IPCC_6A_SolidWaste": ["4.A", "4.B"],
    "IPCC_3C1_BiomassBurning": ["3.C.1"],
    "IPCC_1B2_OilGas": ["1.B.2"],
    "IPCC_4D_Wastewater": ["4.D"]
}


def main():
    parser = argparse.ArgumentParser(description="Agent D: Extract and disaggregate EDGAR sectoral emissions.")
    parser.add_argument("--edgar_csv", default="01_raw_data/auxiliary/edgar_inventory/EDGAR_India_CH4_Sectors_1970_2024.csv")
    parser.add_argument("--output_dir", default="02_processed_data/attribution")
    args = parser.parse_args()

    assert os.path.exists(args.edgar_csv), f"EDGAR CSV not found: {args.edgar_csv}"
    os.makedirs(args.output_dir, exist_ok=True)

    logger.info(f"Loading EDGAR sectoral inventory from {args.edgar_csv}...")
    df_raw = pd.read_csv(args.edgar_csv)

    rows = []
    summary_dict = {}

    for sector_tag, ipcc_codes in SECTOR_MAPPING.items():
        sub = df_raw[df_raw["ipcc_code_2006_for_standard_report"].isin(ipcc_codes)]
        if len(sub) == 0:
            logger.warning(f"No records found for {sector_tag} ({ipcc_codes})")
            continue

        # Emissions in kt (kilo-tonnes = Gg) CH4 / yr
        emissions_kt = {}
        emissions_tg = {}
        for yr in YEARS:
            val_kt = float(sub[yr].sum())
            emissions_kt[yr] = val_kt
            emissions_tg[f"{yr}_Tg"] = val_kt / 1000.0

        mean_kt = np.mean(list(emissions_kt.values()))
        mean_tg = mean_kt / 1000.0

        row = {
            "SECTOR_TAG": sector_tag,
            "IPCC_CODES": "+".join(ipcc_codes),
            "DESCRIPTION": ", ".join(sub["ipcc_code_2006_for_standard_report_name"].unique()),
            "MEAN_2020_2024_KT_A": round(mean_kt, 2),
            "MEAN_2020_2024_TG_A": round(mean_tg, 4)
        }
        for yr in YEARS:
            row[f"KT_{yr.replace('Y_', '')}"] = round(emissions_kt[yr], 2)
            row[f"TG_{yr.replace('Y_', '')}"] = round(emissions_tg[f"{yr}_Tg"], 4)

        rows.append(row)
        summary_dict[sector_tag] = {
            "mean_kt_per_year": round(mean_kt, 2),
            "mean_tg_per_year": round(mean_tg, 4),
            "ipcc_codes": ipcc_codes
        }

    df_out = pd.DataFrame(rows)
    out_csv = os.path.join(args.output_dir, "EDGAR_Sectoral_Emissions_India_2020-2024.csv")
    df_out.to_csv(out_csv, index=False)
    logger.info(f"Saved sector-disaggregated EDGAR table to {out_csv}")

    out_json = os.path.join(args.output_dir, "EDGAR_Sectoral_Summary.json")
    with open(out_json, "w") as f:
        json.dump(summary_dict, f, indent=2)
    logger.info(f"Saved sectoral summary JSON to {out_json}")

    # Log national sectoral breakdown
    total_tg = df_out["MEAN_2020_2024_TG_A"].sum()
    logger.info(f"--- National 2020-2024 Mean EDGAR Methane: {total_tg:.2f} Tg CH4/yr ---")
    for _, r in df_out.iterrows():
        pct = (r["MEAN_2020_2024_TG_A"] / total_tg) * 100.0
        logger.info(f"  {r['SECTOR_TAG']:<25}: {r['MEAN_2020_2024_TG_A']:>7.3f} Tg/a ({pct:>5.1f}%)")

    logger.info("=== AGENT D: EDGAR DISAGGREGATION COMPLETE ===")


if __name__ == "__main__":
    main()

