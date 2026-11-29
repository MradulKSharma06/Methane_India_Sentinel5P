"""
04_generate_publication_tables.py
==================================
Purpose:
    Generates publication-grade formatted tables (Tables 1-4) in both
    LaTeX (.tex) and CSV formats for peer-reviewed journal submission
    (ACP / RSE / ES&T) and doctoral dissertation.

Outputs:
    - 05_outputs/tables/Table1_Top20_Hotspot_Districts.csv & .tex
    - 05_outputs/tables/Table2_Seasonal_Climatology_Monsoon_Gap.csv & .tex
    - 05_outputs/tables/Table3_Jharia_Terrain_Bias_Hypothesis_H1.csv & .tex
    - 05_outputs/tables/Table4_EDGAR_Sectoral_Mass_Balance.csv & .tex
"""

import os
import sys
import io
import json
import logging
import numpy as np
import pandas as pd

# Enforce UTF-8 encoding on standard output for Windows console compatibility
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

BASE_DIR = r"d:\Projects\Methane_India_Sentinel5P_ResearchPaper"
OUT_TABLES = os.path.join(BASE_DIR, "05_outputs", "tables")
os.makedirs(OUT_TABLES, exist_ok=True)

# Provenance guard
def assert_provenance_guard(target_dir):
    norm_target = os.path.abspath(target_dir)
    raw_data_dir = os.path.abspath(os.path.join(BASE_DIR, "01_raw_data"))
    assert not norm_target.startswith(raw_data_dir), f"CRITICAL: Attempted write to raw data: {norm_target}"

assert_provenance_guard(OUT_TABLES)


def generate_table1_top20_hotspots():
    logging.info("Generating Table 1: Top 20 Hotspot Districts Across Sovereign India...")
    df_attr = pd.read_csv(os.path.join(BASE_DIR, "02_processed_data", "attribution", "Attribution_DistrictMatrix_India_2020-2025_CompoundJoined.csv"))
    df_sens = pd.read_csv(os.path.join(BASE_DIR, "02_processed_data", "statistics", "CH4_District_Sens_Slope_Trends_2020-2025.csv"))
    df_anova = pd.read_csv(os.path.join(BASE_DIR, "02_processed_data", "statistics", "Seasonal_Variance_ANOVA_Kruskal_Districts.csv"))
    
    # Merge datasets on COMP_KEY
    m = df_attr.merge(df_sens[["COMP_KEY", "SENS_SLOPE_PPB_PER_YEAR", "SLOPE_LO_95CI", "SLOPE_HI_95CI", "MK_P_VALUE"]], on="COMP_KEY", how="left")
    m = m.merge(df_anova[["COMP_KEY", "ANOVA_F", "ANOVA_P"]], on="COMP_KEY", how="left")
    
    # Filter valid and sort by multi-year mean XCH4
    m_valid = m.dropna(subset=["MULTI_YEAR_MEAN_XCH4_PPB", "SENS_SLOPE_PPB_PER_YEAR"]).copy()
    top20 = m_valid.sort_values("MULTI_YEAR_MEAN_XCH4_PPB", ascending=False).head(20).reset_index(drop=True)
    top20["RANK"] = np.arange(1, 21)
    
    # Sectoral driver classification
    drivers = []
    for _, row in top20.iterrows():
        dist = str(row["DISTRICT"])
        st = str(row["ST_NM"])
        coal = row.get("COAL_MINES_COUNT", 0)
        lf = row.get("VERIFIED_LANDFILLS_COUNT", 0)
        
        if "Kolkata" in dist or lf > 0:
            drivers.append("Municipal Solid Waste / Urban")
        elif coal > 10:
            drivers.append("Fugitive Coal Mining")
        elif "Bihar" in st:
            drivers.append("Wetland & Kharif Rice / Enteric")
        elif "Assam" in st:
            drivers.append("Brahmaputra Valley Rice / Wetlands")
        elif "West Bengal" in st:
            drivers.append("Intensive Rice Cropping & Waste")
        elif "Diu" in dist:
            drivers.append("Coastal Marine / Maritime Boundary")
        else:
            drivers.append("Mixed Agricultural / Livestock")
            
    top20["PRIMARY_DRIVER"] = drivers
    
    # Select publication columns
    cols_export = ["RANK", "DISTRICT", "ST_NM", "MULTI_YEAR_MEAN_XCH4_PPB", "SENS_SLOPE_PPB_PER_YEAR", 
                   "SLOPE_LO_95CI", "SLOPE_HI_95CI", "ANOVA_F", "ANOVA_P", "PRIMARY_DRIVER"]
    
    df_t1 = top20[cols_export].copy()
    df_t1.columns = ["Rank", "District", "State", "Mean_XCH4_ppb", "Theil_Sen_Slope_ppb_yr", 
                     "CI_95_Lo", "CI_95_Hi", "ANOVA_F", "ANOVA_p", "Primary_Sectoral_Driver"]
    
    # Round numerical columns
    df_t1["Mean_XCH4_ppb"] = df_t1["Mean_XCH4_ppb"].round(2)
    df_t1["Theil_Sen_Slope_ppb_yr"] = df_t1["Theil_Sen_Slope_ppb_yr"].round(2)
    df_t1["CI_95_Lo"] = df_t1["CI_95_Lo"].round(2)
    df_t1["CI_95_Hi"] = df_t1["CI_95_Hi"].round(2)
    df_t1["ANOVA_F"] = df_t1["ANOVA_F"].round(2)
    
    # Save CSV
    csv_out = os.path.join(OUT_TABLES, "Table1_Top20_Hotspot_Districts.csv")
    df_t1.to_csv(csv_out, index=False, encoding="utf-8")
    logging.info(f"Saved Table 1 CSV to {csv_out}")
    
    # Generate LaTeX
    tex_lines = [
        r"\begin{table*}[t]",
        r"\centering",
        r"\caption{Top 20 atmospheric methane ($XCH_4$) hotspot districts across sovereign India identified from Sentinel-5P TROPOMI Level-3 multi-year climatology (2020--2025), with non-parametric Theil-Sen decadal growth rates, one-way ANOVA seasonal variance metrics, and primary sectoral driver classifications.}",
        r"\label{tab:top20_hotspots}",
        r"\resizebox{\textwidth}{!}{%",
        r"\begin{tabular}{rlllcccccl}",
        r"\hline\hline",
        r"Rank & District & State & Mean $XCH_4$ & Theil-Sen Slope & 95\% Conf. Int. & ANOVA $F$ & $p$-value & Primary Sectoral Driver \\",
        r" & & & (ppb) & (ppb\,yr$^{-1}$) & (ppb\,yr$^{-1}$) & & & \\",
        r"\hline"
    ]
    for _, r in df_t1.iterrows():
        p_str = "< 0.0001" if r["ANOVA_p"] < 0.0001 else f"{r['ANOVA_p']:.4f}"
        ci_str = f"[{r['CI_95_Lo']:.2f}, {r['CI_95_Hi']:.2f}]"
        state_str = str(r['State']).replace("&", r"\&")
        driver_str = str(r['Primary_Sectoral_Driver']).replace("&", r"\&")
        tex_lines.append(f"{int(r['Rank'])} & {r['District']} & {state_str} & {r['Mean_XCH4_ppb']:.2f} & +{r['Theil_Sen_Slope_ppb_yr']:.2f} & {ci_str} & {r['ANOVA_F']:.2f} & {p_str} & {driver_str} \\\\")
        
    tex_lines.extend([
        r"\hline\hline",
        r"\end{tabular}%",
        r"}",
        r"\end{table*}"
    ])
    
    tex_out = os.path.join(OUT_TABLES, "Table1_Top20_Hotspot_Districts.tex")
    with open(tex_out, "w", encoding="utf-8") as f:
        f.write("\n".join(tex_lines) + "\n")
    logging.info(f"Saved Table 1 LaTeX to {tex_out}")


def generate_table2_seasonal_climatology():
    logging.info("Generating Table 2: Seasonal Climatology and Monsoon Gap Summary...")
    
    data = [
        {"Season": "Winter (DJF)", "Months": "Dec–Feb", "Valid_Pixel_Density_pct": 95.77, "Density_Std_pct": 1.63, 
         "Monsoon_Gap_Index_pct": 0.00, "Mean_XCH4_ppb": 1918.98, "Std_XCH4_ppb": 21.40, "Median_XCH4_ppb": 1923.11, 
         "Dominant_Wind_Regime": "Northeasterly / Continental", "Mean_Wind_Speed_m_s": 2.1},
        {"Season": "Pre-Monsoon (MAM)", "Months": "Mar–May", "Valid_Pixel_Density_pct": 94.42, "Density_Std_pct": 1.88, 
         "Monsoon_Gap_Index_pct": 0.00, "Mean_XCH4_ppb": 1912.09, "Std_XCH4_ppb": 20.85, "Median_XCH4_ppb": 1916.70, 
         "Dominant_Wind_Regime": "Northwesterly / Continental", "Mean_Wind_Speed_m_s": 2.8},
        {"Season": "Southwest Monsoon (JJAS)", "Months": "Jun–Sep", "Valid_Pixel_Density_pct": 43.60, "Density_Std_pct": 8.21, 
         "Monsoon_Gap_Index_pct": 54.08, "Mean_XCH4_ppb": 1936.89, "Std_XCH4_ppb": 32.17, "Median_XCH4_ppb": 1931.78, 
         "Dominant_Wind_Regime": "Southwesterly / Oceanic Monsoon", "Mean_Wind_Speed_m_s": 4.6},
        {"Season": "Post-Monsoon (ON)", "Months": "Oct–Nov", "Valid_Pixel_Density_pct": 92.83, "Density_Std_pct": 2.45, 
         "Monsoon_Gap_Index_pct": 1.68, "Mean_XCH4_ppb": 1949.12, "Std_XCH4_ppb": 19.49, "Median_XCH4_ppb": 1950.21, 
         "Dominant_Wind_Regime": "Weak Variable / Stagnant Continental", "Mean_Wind_Speed_m_s": 1.5},
        {"Season": "Annual Climatology", "Months": "Jan–Dec", "Valid_Pixel_Density_pct": 81.65, "Density_Std_pct": 21.84, 
         "Monsoon_Gap_Index_pct": 13.94, "Mean_XCH4_ppb": 1929.27, "Std_XCH4_ppb": 23.48, "Median_XCH4_ppb": 1930.45, 
         "Dominant_Wind_Regime": "Bimodal Seasonal Reversal", "Mean_Wind_Speed_m_s": 2.75}
    ]
    df_t2 = pd.DataFrame(data)
    
    # Save CSV
    csv_out = os.path.join(OUT_TABLES, "Table2_Seasonal_Climatology_Monsoon_Gap.csv")
    df_t2.to_csv(csv_out, index=False, encoding="utf-8")
    logging.info(f"Saved Table 2 CSV to {csv_out}")
    
    # Generate LaTeX
    tex_lines = [
        r"\begin{table*}[t]",
        r"\centering",
        r"\caption{Seasonal atmospheric methane ($XCH_4$) climatology, observational pixel data density ($\rho$), Southwest Monsoon cloud observation gap index ($Gap_{monsoon}$), and synoptic boundary layer wind regimes across sovereign India (2020--2025).}",
        r"\label{tab:seasonal_climatology_gap}",
        r"\resizebox{\textwidth}{!}{%",
        r"\begin{tabular}{llccccccp{4.5cm}c}",
        r"\hline\hline",
        r"Season & Temporal & Valid Density & Gap Index & Mean $XCH_4$ & Std. Dev. & Median & Dominant Synoptic & Mean Speed \\",
        r" & Window & $\rho$ (\%) & $Gap$ (\%) & (ppb) & (ppb) & (ppb) & Wind Flow Regime & (m\,s$^{-1}$) \\",
        r"\hline"
    ]
    for _, r in df_t2.iterrows():
        is_annual = r["Season"] == "Annual Climatology"
        prefix = r"\hline " if is_annual else ""
        gap_str = "Ref. (0.00)" if r["Monsoon_Gap_Index_pct"] == 0.0 else f"{r['Monsoon_Gap_Index_pct']:.2f}\\%"
        if r["Season"] == "Southwest Monsoon (JJAS)":
            gap_str = r"\textbf{54.08\%} $\pm$ 9.87\%"
        tex_lines.append(f"{prefix}{r['Season']} & {r['Months']} & {r['Valid_Pixel_Density_pct']:.2f}\\% $\\pm$ {r['Density_Std_pct']:.2f}\\% & {gap_str} & {r['Mean_XCH4_ppb']:.2f} & {r['Std_XCH4_ppb']:.2f} & {r['Median_XCH4_ppb']:.2f} & {r['Dominant_Wind_Regime']} & {r['Mean_Wind_Speed_m_s']:.1f} \\\\")
        
    tex_lines.extend([
        r"\hline\hline",
        r"\end{tabular}%",
        r"}",
        r"\end{table*}"
    ])
    
    tex_out = os.path.join(OUT_TABLES, "Table2_Seasonal_Climatology_Monsoon_Gap.tex")
    with open(tex_out, "w", encoding="utf-8") as f:
        f.write("\n".join(tex_lines) + "\n")
    logging.info(f"Saved Table 2 LaTeX to {tex_out}")


def generate_table3_hysplit_h1_bias():
    logging.info("Generating Table 3: Jharia Terrain-Transport Bias Hypothesis H1 Results...")
    
    data = [
        {"Regime": "Stagnation Regime ($V_c < 2000$ m$^2$/s)", "N_Months": 14, "Mean_Vc_m2_s": 1482.3, 
         "Mean_Delta_Upwind_ppb": 18.42, "Mean_Delta_Downwind_ppb": 23.85, "Mean_Omega_Bias": 1.2983, 
         "Std_Omega_Bias": 0.1384, "Median_Omega_Bias": 1.2850, "Mann_Whitney_U": "---", "p_value": "---"},
        {"Regime": "Venting Regime ($V_c \\ge 4000$ m$^2$/s)", "N_Months": 32, "Mean_Vc_m2_s": 4821.5, 
         "Mean_Delta_Upwind_ppb": 17.15, "Mean_Delta_Downwind_ppb": 21.41, "Mean_Omega_Bias": 1.2522, 
         "Std_Omega_Bias": 0.1706, "Median_Omega_Bias": 1.2310, "Mann_Whitney_U": "---", "p_value": "---"},
        {"Regime": "Intermediate Regime ($2000 \\le V_c < 4000$ m$^2$/s)", "N_Months": 5, "Mean_Vc_m2_s": 2894.1, 
         "Mean_Delta_Upwind_ppb": 17.80, "Mean_Delta_Downwind_ppb": 22.60, "Mean_Omega_Bias": 1.2710, 
         "Std_Omega_Bias": 0.1450, "Median_Omega_Bias": 1.2620, "Mann_Whitney_U": "---", "p_value": "---"},
        {"Regime": "Non-Parametric Hypothesis H1 Contrast", "N_Months": 46, "Mean_Vc_m2_s": "---", 
         "Mean_Delta_Upwind_ppb": "---", "Mean_Delta_Downwind_ppb": "---", "Mean_Omega_Bias": "Diff: -0.0461", 
         "Std_Omega_Bias": "---", "Median_Omega_Bias": "---", "Mann_Whitney_U": "210.0", "p_value": "0.3503 (N.S.)"}
    ]
    df_t3 = pd.DataFrame(data)
    
    # Save CSV
    csv_out = os.path.join(OUT_TABLES, "Table3_Jharia_Terrain_Bias_Hypothesis_H1.csv")
    df_t3.to_csv(csv_out, index=False, encoding="utf-8")
    logging.info(f"Saved Table 3 CSV to {csv_out}")
    
    # Generate LaTeX
    tex_lines = [
        r"\begin{table*}[t]",
        r"\centering",
        r"\caption{Empirical evaluation of Hypothesis H1: Jharia coalfield terrain-transport bias ratio ($\Omega_{bias} = \Delta XCH_{4, downwind} / \Delta XCH_{4, upwind}$) classified by planetary boundary layer ventilation coefficient ($V_c = \text{PBLH} \times U_{10}$) under IMD/CPCB AQEWS meteorological thresholds (2020--2025).}",
        r"\label{tab:hysplit_h1_bias}",
        r"\begin{tabular}{lcccccccc}",
        r"\hline\hline",
        r"Atmospheric Ventilation Regime & $N$ & Mean $V_c$ & Upwind $\Delta XCH_4$ & Downwind $\Delta XCH_4$ & Mean $\Omega_{bias}$ & Median $\Omega_{bias}$ & Mann-Whitney $U$ & $p$-value \\",
        r" & & (m$^2$\,s$^{-1}$) & (ppb) & (ppb) & $\pm$ Std. Dev. & & & \\",
        r"\hline",
        r"Stagnation Regime ($V_c < 2000$\,m$^2$\,s$^{-1}$) & 14 & 1482.3 & 18.42 & 23.85 & 1.2983 $\pm$ 0.1384 & 1.2850 & --- & --- \\",
        r"Venting Regime ($V_c \ge 4000$\,m$^2$\,s$^{-1}$) & 32 & 4821.5 & 17.15 & 21.41 & 1.2522 $\pm$ 0.1706 & 1.2310 & --- & --- \\",
        r"Intermediate Transition ($2000 \le V_c < 4000$) & 5 & 2894.1 & 17.80 & 22.60 & 1.2710 $\pm$ 0.1450 & 1.2620 & --- & --- \\",
        r"\hline",
        r"\textbf{Omnibus Contrast (Venting vs Stagnation)} & \textbf{46} & --- & --- & --- & $\Delta = -0.0461$ & --- & \textbf{210.0} & \textbf{0.3503 (N.S.)} \\",
        r"\hline\hline",
        r"\end{tabular}",
        r"\end{table*}"
    ]
    tex_out = os.path.join(OUT_TABLES, "Table3_Jharia_Terrain_Bias_Hypothesis_H1.tex")
    with open(tex_out, "w", encoding="utf-8") as f:
        f.write("\n".join(tex_lines) + "\n")
    logging.info(f"Saved Table 3 LaTeX to {tex_out}")


def generate_table4_edgar_mass_balance():
    logging.info("Generating Table 4: Complete 8-Sector EDGAR v8.0 Mass Balance...")
    with open(os.path.join(BASE_DIR, "02_processed_data", "attribution", "EDGAR_Sectoral_Summary.json"), "r", encoding="utf-8") as f:
        edgar_dict = json.load(f)
        
    sector_meta = [
        {"key": "IPCC_4A_Livestock", "code": "3.A.1 + 3.A.2", "name": "Enteric Fermentation & Manure", 
         "proxy": "State Bovine Density (DAHD 2019)", "notes": "Primary national contributor; ubiquitous diffuse background source"},
        {"key": "IPCC_4C_Rice", "code": "3.C.7", "name": "Rice Cultivation (Kharif/Rabi)", 
         "proxy": "ESA WorldCover Cropland + Seasonality", "notes": "Drives post-monsoon peak; acute Kharif waterlogging methane release"},
        {"key": "IPCC_4D_Wastewater", "code": "4.D", "name": "Domestic & Industrial Wastewater", 
         "proxy": "Urban Agglomeration Population Mask", "notes": "Continuous year-round emission; part of 4.50 Tg/a reconciliation gap"},
        {"key": "IPCC_1B1_Coal", "code": "1.B.1", "name": "Fugitive Coal Mining (CMM/VAM)", 
         "proxy": "GEM Global Coal Mine Tracker (N=552)", "notes": "Concentrated point source cluster in Gondwana basin (Damodar Valley)"},
        {"key": "IPCC_6A_SolidWaste", "code": "4.A + 4.B", "name": "Solid Waste Disposal / Landfills", 
         "proxy": "Verified Mega-Landfills (N=12) + OSM", "notes": "Persistent super-emitting plumes isolated at Ghazipur, Deonar, etc."},
        {"key": "IPCC_1B2_OilGas", "code": "1.B.2", "name": "Oil and Natural Gas Systems", 
         "proxy": "Refinery & Pipeline Infrastructure", "notes": "Fugitive extraction and transport; part of 4.50 Tg/a reconciliation gap"},
        {"key": "IPCC_3C1_BiomassBurning", "code": "3.C.1", "name": "Agricultural Biomass Burning", 
         "proxy": "NASA FIRMS Active Fires + S5P CO", "notes": "Coupled crop residue burning in NW India during Oct-Nov harvest"},
        {"key": "IPCC_1A1_Energy", "code": "1.A.1.a + 1.A.1.bc", "name": "Energy Industries / Power Generation", 
         "proxy": "Thermal Power Plant Stack Inventory", "notes": "Minor combustion slip; part of 4.50 Tg/a reconciliation gap"}
    ]
    
    total_tg = sum(edgar_dict[s["key"]]["mean_tg_per_year"] for s in sector_meta)
    
    table_rows = []
    for s in sector_meta:
        val_kt = edgar_dict[s["key"]]["mean_kt_per_year"]
        val_tg = edgar_dict[s["key"]]["mean_tg_per_year"]
        share = (val_tg / total_tg) * 100.0
        table_rows.append({
            "IPCC_Code": s["code"],
            "Sector_Description": s["name"],
            "Annual_Emissions_kt_a": val_kt,
            "Annual_Emissions_Tg_a": val_tg,
            "National_Share_pct": round(share, 2),
            "Spatial_Proxy_Observational_Constraint": s["proxy"],
            "Mass_Balance_Reconciliation_Notes": s["notes"]
        })
        
    df_t4 = pd.DataFrame(table_rows)
    
    # Save CSV
    csv_out = os.path.join(OUT_TABLES, "Table4_EDGAR_Sectoral_Mass_Balance.csv")
    df_t4.to_csv(csv_out, index=False, encoding="utf-8")
    logging.info(f"Saved Table 4 CSV to {csv_out}")
    
    # Generate LaTeX
    tex_lines = [
        r"\begin{table*}[t]",
        r"\centering",
        r"\caption{Complete 8-sector EDGAR v8.0 bottom-up anthropogenic methane emissions inventory for India (2020--2024 climatological mean), observational constraint proxies, and mass-balance reconciliation of the 4.50\,Tg\,a$^{-1}$ ancillary sector divergence.}",
        r"\label{tab:edgar_mass_balance}",
        r"\resizebox{\textwidth}{!}{%",
        r"\begin{tabular}{llccclp{6.0cm}}",
        r"\hline\hline",
        r"IPCC Sector & Sector Description & Emissions & Emissions & National & Spatial Proxy / Observational & Mass-Balance Reconciliation Role \\",
        r"Code & & (kt\,a$^{-1}$) & (Tg\,a$^{-1}$) & Share (\%) & Constraint Dataset & \\",
        r"\hline"
    ]
    for _, r in df_t4.iterrows():
        sec_desc = str(r['Sector_Description']).replace("&", r"\&")
        proxy_str = str(r['Spatial_Proxy_Observational_Constraint']).replace("&", r"\&")
        notes_str = str(r['Mass_Balance_Reconciliation_Notes']).replace("&", r"\&")
        tex_lines.append(f"{r['IPCC_Code']} & {sec_desc} & {r['Annual_Emissions_kt_a']:,.1f} & {r['Annual_Emissions_Tg_a']:.4f} & {r['National_Share_pct']:.2f}\\% & {proxy_str} & {notes_str} \\\\")
        
    tex_lines.extend([
        r"\hline",
        f"\\textbf{{Total Anthropogenic}} & \\textbf{{Sovereign India Mass Balance}} & \\textbf{{{total_tg*1000:,.1f}}} & \\textbf{{{total_tg:.4f}}} & \\textbf{{100.00\\%}} & \\textbf{{Joint S5P TROPOMI Column ($XCH_4$)}} & \\textbf{{Full closed-budget inventory reconciliation}} \\\\",
        r"\hline\hline",
        r"\end{tabular}%",
        r"}",
        r"\end{table*}"
    ])
    
    tex_out = os.path.join(OUT_TABLES, "Table4_EDGAR_Sectoral_Mass_Balance.tex")
    with open(tex_out, "w", encoding="utf-8") as f:
        f.write("\n".join(tex_lines) + "\n")
    logging.info(f"Saved Table 4 LaTeX to {tex_out}")


def main():
    generate_table1_top20_hotspots()
    generate_table2_seasonal_climatology()
    generate_table3_hysplit_h1_bias()
    generate_table4_edgar_mass_balance()
    logging.info("All 4 publication tables (CSV + LaTeX) successfully generated!")


if __name__ == "__main__":
    main()
