import json
import numpy as np
from scipy import stats


def main():
    # --- 1. Generate deterministic paired arrays ---
    rng = np.random.default_rng(42)
    N = 200
    legacy = rng.normal(loc=100.0, scale=5.0, size=N)
    perturbation = rng.normal(loc=0.05, scale=0.5, size=N)
    new_system = legacy + perturbation

    # --- 2. Compute difference array ---
    diff = legacy - new_system  # element-wise differences

    # --- 3. Normality check on differences (Shapiro-Wilk) ---
    shapiro_result = stats.shapiro(diff)
    normality_p = float(shapiro_result.pvalue)
    normality_test_name = "shapiro"

    # --- 4. Choose and run paired test ---
    if normality_p > 0.05:
        # Parametric: paired t-test
        test_result = stats.ttest_rel(legacy, new_system)
        paired_test_name = "ttest_rel"
    else:
        # Non-parametric: Wilcoxon signed-rank test
        test_result = stats.wilcoxon(legacy, new_system)
        paired_test_name = "wilcoxon"

    test_statistic = float(test_result.statistic)
    p_value = float(test_result.pvalue)

    # --- 5. Compute Cohen's d_z ---
    mean_diff = float(np.mean(diff))
    sd_diff = float(np.std(diff, ddof=1))  # sample standard deviation
    cohens_dz = mean_diff / sd_diff

    # --- 6. Determine effect magnitude ---
    abs_dz = abs(cohens_dz)
    if abs_dz < 0.2:
        effect_magnitude = "negligible"
    elif abs_dz < 0.5:
        effect_magnitude = "small"
    elif abs_dz < 0.8:
        effect_magnitude = "medium"
    else:
        effect_magnitude = "large"

    # --- 7. Set equivalence flag ---
    equivalent = bool(p_value > 0.05 and abs_dz < 0.2)

    # --- 8. Build and write JSON report ---
    report = {
        "n_pairs": int(N),
        "mean_diff": mean_diff,
        "sd_diff": sd_diff,
        "normality_test": normality_test_name,
        "normality_p": normality_p,
        "paired_test": paired_test_name,
        "test_statistic": test_statistic,
        "p_value": p_value,
        "cohens_dz": float(cohens_dz),
        "effect_magnitude": effect_magnitude,
        "equivalent": equivalent,
    }

    with open("reconciliation_report.json", "w") as f:
        json.dump(report, f, indent=2)

    print("Reconciliation report written to reconciliation_report.json")
    print(f"  paired_test   : {paired_test_name}")
    print(f"  p_value       : {p_value:.6f}")
    print(f"  cohens_dz     : {cohens_dz:.6f}")
    print(f"  effect_mag    : {effect_magnitude}")
    print(f"  equivalent    : {equivalent}")


if __name__ == "__main__":
    main()
