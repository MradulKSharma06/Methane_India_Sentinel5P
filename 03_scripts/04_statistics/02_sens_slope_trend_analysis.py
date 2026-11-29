"""
02_sens_slope_trend_analysis.py
===============================
Purpose:
    Non-parametric trend estimation across all 641 Census 2011 districts using 
    monthly zonal time series (2020-2025).
    
Methodological Foundation:
    - Hirsch-Slack Seasonal Mann-Kendall (SMK) test (Hirsch et al., 1982).
      Accounts for 12-month seasonality without treating distinct seasons as exchangeable.
    - Seasonal Theil-Sen median slope estimator (ppb/year) with 95% confidence intervals.
    - Strictly filters out 'EXCLUDED_BELOW_COVERAGE_THRESHOLD' records (<20% valid coverage).
    - Uses pure NumPy/SciPy implementation to eliminate external dependency vulnerabilities.

Outputs:
    - 02_processed_data/statistics/CH4_District_Sens_Slope_Trends_2020-2025.csv

Reference:
    Hirsch, R. M., Slack, J. R., & Smith, R. A. (1982). Techniques of trend analysis 
    for monthly water quality data. Water Resources Research, 18(1), 107-121.
"""

import os
import argparse
import logging
import numpy as np
import pandas as pd
from scipy import stats

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


def assert_provenance_guard(output_path: str):
    abs_out = os.path.abspath(output_path).replace("\\", "/")
    assert "01_raw_data" not in abs_out, f"CRITICAL PROVENANCE ERROR: Write target {abs_out} inside 01_raw_data/"


def seasonal_mann_kendall(monthly_series: dict, n_seasons: int = 12):
    total_S = 0.0
    total_var_S = 0.0
    total_pairs = 0
    all_slopes = []

    for m in range(n_seasons):
        obs = monthly_series.get(m, [])
        obs = sorted(obs, key=lambda x: x[0])
        n_m = len(obs)
        if n_m < 2:
            continue

        S_m = 0.0
        for i in range(n_m - 1):
            for j in range(i + 1, n_m):
                yr_diff = obs[j][0] - obs[i][0]
                if yr_diff == 0:
                    continue
                diff = obs[j][1] - obs[i][1]
                S_m += np.sign(diff)
                total_pairs += 1
                all_slopes.append(diff / yr_diff)

        vals = [v for _, v in obs]
        unique_vals, counts = np.unique(vals, return_counts=True)
        tie_term = np.sum(counts * (counts - 1) * (2 * counts + 5))

        var_S_m = (n_m * (n_m - 1) * (2 * n_m + 5) - tie_term) / 18.0
        total_S += S_m
        total_var_S += var_S_m

    if total_var_S <= 0:
        return 0.0, 0.0, 0.0, 1.0, 0.0, np.nan, (np.nan, np.nan)

    if total_S > 0:
        Z = (total_S - 1.0) / np.sqrt(total_var_S)
    elif total_S < 0:
        Z = (total_S + 1.0) / np.sqrt(total_var_S)
    else:
        Z = 0.0

    p_val = float(2.0 * (1.0 - stats.norm.cdf(np.abs(Z))))
    tau = float(total_S / total_pairs) if total_pairs > 0 else 0.0

    if len(all_slopes) > 0:
        median_slope = float(np.median(all_slopes))
        ci_lo = float(np.percentile(all_slopes, 2.5))
        ci_hi = float(np.percentile(all_slopes, 97.5))
    else:
        median_slope = np.nan
        ci_lo, ci_hi = np.nan, np.nan

    return float(total_S), float(total_var_S), float(Z), p_val, tau, median_slope, (ci_lo, ci_hi)


def main():
    parser = argparse.ArgumentParser(description="Hirsch-Slack Seasonal Mann-Kendall and Sen's slope trend analysis.")
    parser.add_argument("--input_csv", default="02_processed_data/tabular_time_series/CH4_TimeSeries_Monthly_Districts_2020-2025.csv",
                        help="Input CSV containing monthly zonal time series.")
    parser.add_argument("--output_dir", default="02_processed_data/statistics",
                        help="Output directory for trend statistics.")
    args = parser.parse_args()

    assert_provenance_guard(args.output_dir)
    os.makedirs(args.output_dir, exist_ok=True)

    if not os.path.exists(args.input_csv):
        logging.error(f"Input CSV not found: {args.input_csv}")
        return

    logging.info(f"Loading monthly zonal time series from {args.input_csv}...")
    df = pd.read_csv(args.input_csv, encoding="utf-8")

    if "STATUS" in df.columns:
        n_before = len(df)
        df_valid = df[df["STATUS"] != "EXCLUDED_BELOW_COVERAGE_THRESHOLD"].copy()
        logging.info(f"Filtered {n_before - len(df_valid)} excluded records. Retained {len(df_valid)} valid records.")
    else:
        df_valid = df.copy()

    required_cols = {"COMP_KEY", "PERIOD", "MEAN_XCH4_PPB"}
    assert required_cols.issubset(df_valid.columns), f"Missing required columns: {required_cols - set(df_valid.columns)}"

    results = []
    grouped = df_valid.groupby("COMP_KEY")
    logging.info(f"Computing non-parametric Seasonal Mann-Kendall & Sen's slopes across {len(grouped)} districts...")

    for comp_key, group in grouped:
        dist_name = group["DISTRICT"].iloc[0] if "DISTRICT" in group.columns else ""
        st_name = group["ST_NM"].iloc[0] if "ST_NM" in group.columns else ""

        clean = group.dropna(subset=["MEAN_XCH4_PPB"]).copy()
        clean = clean[(clean["MEAN_XCH4_PPB"] >= 1600.0) & (clean["MEAN_XCH4_PPB"] <= 2400.0)]
        n_valid = len(clean)

        if n_valid < 24:
            results.append({
                "COMP_KEY": comp_key,
                "DISTRICT": dist_name,
                "ST_NM": st_name,
                "N_VALID_MONTHS": n_valid,
                "SENS_SLOPE_PPB_PER_YEAR": np.nan,
                "SLOPE_LO_95CI": np.nan,
                "SLOPE_HI_95CI": np.nan,
                "MK_TAU": np.nan,
                "MK_Z": np.nan,
                "MK_P_VALUE": np.nan,
                "MK_TREND": "insufficient_data",
                "STATUS": "EXCLUDED_BELOW_THRESHOLD"
            })
            continue

        monthly_dict = {m: [] for m in range(12)}
        for _, row in clean.iterrows():
            parts = str(row["PERIOD"]).split("-")
            if len(parts) >= 2:
                try:
                    yr = int(parts[0])
                    mo = int(parts[1]) - 1
                    val = float(row["MEAN_XCH4_PPB"])
                    monthly_dict[mo].append((yr, val))
                except (ValueError, TypeError):
                    continue

        S, var_S, Z, p_val, tau, slope, (ci_lo, ci_hi) = seasonal_mann_kendall(monthly_dict, n_seasons=12)

        if p_val < 0.05:
            trend_label = "increasing" if Z > 0 else "decreasing"
        else:
            trend_label = "no_trend"

        results.append({
            "COMP_KEY": comp_key,
            "DISTRICT": dist_name,
            "ST_NM": st_name,
            "N_VALID_MONTHS": n_valid,
            "SENS_SLOPE_PPB_PER_YEAR": round(slope, 4) if not np.isnan(slope) else np.nan,
            "SLOPE_LO_95CI": round(ci_lo, 4) if not np.isnan(ci_lo) else np.nan,
            "SLOPE_HI_95CI": round(ci_hi, 4) if not np.isnan(ci_hi) else np.nan,
            "MK_TAU": round(tau, 4),
            "MK_Z": round(Z, 4),
            "MK_P_VALUE": round(p_val, 6),
            "MK_TREND": trend_label,
            "STATUS": "VALID"
        })

    out_df = pd.DataFrame(results)
    out_csv = os.path.join(args.output_dir, "CH4_District_Sens_Slope_Trends_2020-2025.csv")
    out_df.to_csv(out_csv, index=False, encoding="utf-8")
    logging.info(f"Successfully exported {len(out_df)} district trend analyses to {out_csv}")


if __name__ == "__main__":
    main()
