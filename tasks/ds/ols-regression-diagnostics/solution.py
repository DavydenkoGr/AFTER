import numpy as np
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.stattools import durbin_watson
import json

# ── 1. Synthesize dataset ──────────────────────────────────────────────────
rng = np.random.default_rng(42)
n = 200

x1 = rng.normal(0, 1, n)
x2 = rng.normal(5, 2, n)
x3 = rng.normal(-3, 1.5, n)

# True relationship: y = 4 + 2.5*x1 - 1.8*x2 + 3.2*x3 + noise
noise = rng.normal(0, 1.5, n)
y = 4.0 + 2.5 * x1 - 1.8 * x2 + 3.2 * x3 + noise

# ── 2. Fit OLS model ───────────────────────────────────────────────────────
predictors = np.column_stack([x1, x2, x3])
X = sm.add_constant(predictors)
X_df = sm.add_constant(
    np.column_stack([x1, x2, x3])
)

# Use a DataFrame-like approach with named columns via pandas
import pandas as pd
df = pd.DataFrame({'x1': x1, 'x2': x2, 'x3': x3})
X_named = sm.add_constant(df)          # columns: const, x1, x2, x3
model = sm.OLS(y, X_named).fit()

# ── 3. Extract model metrics ───────────────────────────────────────────────
r_squared     = float(model.rsquared)
adj_r_squared = float(model.rsquared_adj)
n_obs         = int(model.nobs)
n_predictors  = int(model.df_model)    # number of predictors excl. intercept

coefficients = {name: float(val) for name, val in model.params.items()}
p_values     = {name: float(val) for name, val in model.pvalues.items()}

# ── 4. Residual diagnostics ────────────────────────────────────────────────
resid = model.resid

# Shapiro-Wilk normality test
shapiro_result = stats.shapiro(resid)
shapiro_stat   = float(shapiro_result.statistic)
shapiro_p      = float(shapiro_result.pvalue)
shapiro_normal = bool(shapiro_p >= 0.05)

# Breusch-Pagan heteroscedasticity test
bp_lm, bp_p_val, bp_fstat, bp_fp = het_breuschpagan(resid, model.model.exog)
bp_stat          = float(bp_lm)
bp_p             = float(bp_p_val)
bp_homoscedastic = bool(bp_p >= 0.05)

# Durbin-Watson independence test
dw_stat      = float(durbin_watson(resid))
dw_independent = bool(1.5 <= dw_stat <= 2.5)

# ── 5. Serialize to JSON ───────────────────────────────────────────────────
results = {
    "r_squared":        r_squared,
    "adj_r_squared":    adj_r_squared,
    "n_obs":            n_obs,
    "n_predictors":     n_predictors,
    "coefficients":     coefficients,
    "p_values":         p_values,
    "shapiro_stat":     shapiro_stat,
    "shapiro_p":        shapiro_p,
    "shapiro_normal":   shapiro_normal,
    "bp_stat":          bp_stat,
    "bp_p":             bp_p,
    "bp_homoscedastic": bp_homoscedastic,
    "durbin_watson":    dw_stat,
    "dw_independent":   dw_independent,
}

with open('ols_results.json', 'w') as f:
    json.dump(results, f, indent=2)

print("ols_results.json written successfully.")
print(f"R-squared: {r_squared:.4f}")
print(f"Adj R-squared: {adj_r_squared:.4f}")
print(f"Shapiro p: {shapiro_p:.4f}  normal={shapiro_normal}")
print(f"BP p: {bp_p:.4f}  homoscedastic={bp_homoscedastic}")
print(f"Durbin-Watson: {dw_stat:.4f}  independent={dw_independent}")
