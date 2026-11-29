"""
03_seasonal_anova_kruskal.py
============================
Purpose:
    Executes one-way ANOVA and non-parametric Kruskal-Wallis tests across the 4 fixed
    seasons (Winter, PreMonsoon, Monsoon, PostMonsoon) across all 641 districts (2020-2025).
    
Methodological Foundation:
    - Parametric 1-way ANOVA (F-statistic, p-value) testing across 4 seasonal groups.
    - Non-parametric Kruskal-Wallis (H-statistic, p-value) testing for distribution shifts.
    - Dunn's post-hoc pairwise test with Bonferroni multiple testing correction for
      statistically significant seasonal contrasts.
    - Strictly filters out 'EXCLUDED_BELOW_COVERAGE_THRESHOLD' records (<20% valid coverage).
    - Uses pure NumPy/SciPy implementation to eliminate external dependency vulnerabilities.

Outputs:
    - 02_processed_data/statistics/Seasonal_Variance_ANOVA_Kruskal_Districts.csv

Reference:
    Dunn, O. J. (1964). Multiple contrasts using rank sums. Technometrics, 6(3), 241-252.
"""

import os
import argparse
import logging
import numpy as np
import pandas as pd
from scipy import stats

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


def assert_provenance_guard(output_path: str):
    """Ensure scripts never write to 01_raw_data/."""
    abs_out = os.path.abspath(output_path).replace("\\", "/")
    assert "01_raw_data" not in abs_out, f"CRITICAL PROVENANCE ERROR: Write target {abs_out} inside 01_raw_data/"


def dunn_posthoc_bonferroni(groups_dict: dict):
    """
    Computes Dunn's non-parametric post-hoc pairwise test with Bonferroni correction.
    
    Parameters:
        groups_dict: dict of {season_name: array_of_values}
        
    Returns:
        List of strings identifying statistically significant pairs at alpha=0.05.
    """
    names = [k for k, v in groups_dict.items() if len(v) > 0]
    k_groups = len(names)
    if k_groups < 2:
        return ""

    # Pool all values and compute overall ranks
    all_vals = []
    group_indices = []
    for idx, name in enumerate(names):
        vals = groups_dict[name]
        all_vals.extend(vals)
        group_indices.extend([idx] * len(vals))

    all_vals = np.array(all_vals, dtype=np.float64)
    group_indices = np.array(group_indices)
    N = len(all_vals)
    if N < 4:
        return ""

    ranks = stats.rankdata(all_vals)

    # Mean rank and sample size per group
    mean_ranks = {}
    sizes = {}
    for idx, name in enumerate(names):
        mask = (group_indices == idx)
        sizes[name] = np.sum(mask)
        mean_ranks[name] = np.mean(ranks[mask])

    # Tie correction term
    _, tie_counts = np.unique(all_vals, return_counts=True)
    tie_adj = np.sum(tie_counts**3 - tie_counts) / (12.0 * (N - 1.0)) if N > 1 else 0.0

    # Number of pairwise comparisons for Bonferroni adjustment
    m_comparisons = k_groups * (k_groups - 1) // 2
    alpha_adj = 0.05 / m_comparisons if m_comparisons > 0 else 0.05

    sig_pairs = []
    for i in range(k_groups):
        for j in range(i + 1, k_groups):
            name_i = names[i]
            name_j = names[j]
            n_i = sizes[name_i]
            n_j = sizes[name_j]
            if n_i == 0 or n_j == 0:
                continue

            se = np.sqrt(((N * (N + 1.0) / 12.0) - tie_adj) * (1.0 / n_i + 1.0 / n_j))
            if se > 0:
                z = np.abs(mean_ranks[name_i] - mean_ranks[name_j]) / se
                p_unadj = 2.0 * (1.0 - stats.norm.cdf(z))
                p_bonf = min(1.0, p_unadj * m_comparisons)
                if p_bonf < 0.05:
                    sig_pairs.append(f"{name_i}_vs_{name_j}(p={p_bonf:.4f})")

    return "; ".join(sig_pairs)


def main():
    parser = argparse.ArgumentParser(description="Test seasonal statistical significance across districts.")
    parser.add_argument("--input_timeseries", 
                        default="02_processed_data/tabular_time_series/CH4_TimeSeries_Seasonal_Districts_2020-2025.csv",
                        help="Input CSV containing seasonal zonal time series.")
    parser.add_argument("--output_csv", 
                        default="02_processed_data/statistics/Seasonal_Variance_ANOVA_Kruskal_Districts.csv",
                        help="Output CSV for variance statistics.")
    args = parser.parse_args()

    assert_provenance_guard(args.output_csv)
    os.makedirs(os.path.dirname(os.path.abspath(args.output_csv)), exist_ok=True)

    if not os.path.exists(args.input_timeseries):
        logging.error(f"Input seasonal CSV not found: {args.input_timeseries}")
        return

    logging.info(f"Loading seasonal time series from {args.input_timeseries}...")
    df = pd.read_csv(args.input_timeseries, encoding="utf-8")

    # Filter out excluded coverage records
    if "STATUS" in df.columns:
        n_before = len(df)
        df_valid = df[df["STATUS"] != "EXCLUDED_BELOW_COVERAGE_THRESHOLD"].copy()
        logging.info(f"Filtered {n_before - len(df_valid)} excluded records. Retained {len(df_valid)} valid records.")
    else:
        df_valid = df.copy()

    # Extract SEASON from PERIOD (e.g. '2020-Winter' -> 'Winter')
    df_valid["SEASON"] = df_valid["PERIOD"].apply(lambda x: str(x).split("-")[1] if "-" in str(x) else str(x))

    results = []

    def evaluate_group(group_df, comp_key, dist_name, st_name):
        seasons_order = ["Winter", "PreMonsoon", "Monsoon", "PostMonsoon"]
        groups_dict = {}
        for s in seasons_order:
            s_vals = group_df[group_df["SEASON"] == s]["MEAN_XCH4_PPB"].dropna().values
            s_vals = s_vals[(s_vals >= 1600.0) & (s_vals <= 2400.0)]
            groups_dict[s] = s_vals

        active_groups = [v for v in groups_dict.values() if len(v) > 0]
        n_active_seasons = len(active_groups)
        total_obs = sum(len(v) for v in active_groups)

        anova_f, anova_p = np.nan, np.nan
        kruskal_h, kruskal_p = np.nan, np.nan
        dunn_sig = ""

        if n_active_seasons >= 2 and total_obs >= 4:
            # 1-way ANOVA
            try:
                f_stat, f_pval = stats.f_oneway(*active_groups)
                anova_f = float(f_stat)
                anova_p = float(f_pval)
            except Exception:
                pass

            # Kruskal-Wallis non-parametric
            try:
                h_stat, h_pval = stats.kruskal(*active_groups)
                kruskal_h = float(h_stat)
                kruskal_p = float(h_pval)
            except Exception:
                pass

            # Post-hoc pairwise Dunn test if Kruskal-Wallis is statistically significant
            if not np.isnan(kruskal_p) and kruskal_p < 0.05:
                dunn_sig = dunn_posthoc_bonferroni(groups_dict)

        return {
            "COMP_KEY": comp_key,
            "DISTRICT": dist_name,
            "ST_NM": st_name,
            "N_SEASONS_WITH_DATA": n_active_seasons,
            "TOTAL_OBSERVATIONS": total_obs,
            "ANOVA_F": round(anova_f, 4) if not np.isnan(anova_f) else np.nan,
            "ANOVA_P": round(anova_p, 6) if not np.isnan(anova_p) else np.nan,
            "KRUSKAL_H": round(kruskal_h, 4) if not np.isnan(kruskal_h) else np.nan,
            "KRUSKAL_P": round(kruskal_p, 6) if not np.isnan(kruskal_p) else np.nan,
            "SIGNIFICANT_AT_005": bool(not np.isnan(kruskal_p) and kruskal_p < 0.05),
            "DUNN_PAIRS_SIGNIFICANT": dunn_sig
        }

    # Evaluate across all districts
    grouped = df_valid.groupby("COMP_KEY")
    logging.info(f"Computing ANOVA and Kruskal-Wallis tests across {len(grouped)} districts...")
    for comp_key, group in grouped:
        dist_name = group["DISTRICT"].iloc[0] if "DISTRICT" in group.columns else ""
        st_name = group["ST_NM"].iloc[0] if "ST_NM" in group.columns else ""
        results.append(evaluate_group(group, comp_key, dist_name, st_name))

    # Evaluate State-level aggregates
    logging.info("Computing State-level aggregated tests...")
    for st_name, group in df_valid.groupby("ST_NM"):
        results.append(evaluate_group(group, f"STATE_{st_name}", f"{st_name}_AGGREGATE", st_name))

    # Evaluate National aggregate
    logging.info("Computing National aggregate test...")
    results.append(evaluate_group(df_valid, "NATIONAL_INDIA", "INDIA_NATIONAL_AGGREGATE", "INDIA"))

    out_df = pd.DataFrame(results)
    out_df.to_csv(args.output_csv, index=False, encoding="utf-8")
    logging.info(f"Successfully saved {len(out_df)} ANOVA/Kruskal-Wallis variance tests to {args.output_csv}")


if __name__ == "__main__":
    main()
