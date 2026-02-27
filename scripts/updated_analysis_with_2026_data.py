import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

# ---------------------------------------------------------
# Question 1: Drying Treatment (30C vs 60C)
# ---------------------------------------------------------
hg_60c = np.array([0.61, 0.60, 0.71, 1.12, 1.17, 1.37, 13.87, 12.92, 12.75])
hg_30c = np.array([0.59, 0.57, 0.65, 1.08, 1.07, 1.37, 13.25, 12.15, 13.12])

# Wilcoxon signed-rank test
w_stat, p_val_w = stats.wilcoxon(hg_60c, hg_30c)
print(f"Wilcoxon Signed-Rank Test: W={w_stat}, p-value={p_val_w:.4f}")

# ---------------------------------------------------------
# Question 2: Temporal Changes
# ---------------------------------------------------------
# Formatting data for Q2
data_temporal = pd.DataFrame({
    'site': ['CF-57']*7 + ['TURAH']*7 + ['FLINT']*5,
    'year': ['2009', '2009', '2013', '2013', '2026', '2026', '2026'] * 2 + ['2009', '2009', '2026', '2026', '2026'],
    'hg': [0.90, 0.51, 0.57, 0.52, 0.61, 0.60, 0.71,
           1.00, 1.03, 1.22, 0.89, 1.12, 1.17, 1.367,
           5.35, 4.24, 13.87, 12.92, 12.75]
})

# Option A: Gamma GLM for Flint Creek
flint_data = data_temporal[data_temporal['site'] == 'FLINT']
glm_gamma = smf.glm("hg ~ C(year)", data=flint_data, family=sm.families.Gamma(link=sm.families.links.Log())).fit()
print("\nGamma GLM Results for Flint Creek:\n", glm_gamma.summary())

# Option B: Non-Parametric Tests
cf57_data = [data_temporal[(data_temporal['site'] == 'CF-57') & (data_temporal['year'] == y)]['hg'].values for y in ['2009', '2013', '2026']]
h_stat_cf, p_val_cf = stats.kruskal(*cf57_data)
print(f"\nKruskal-Wallis (CF-57): H={h_stat_cf:.4f}, p-value={p_val_cf:.4f}")

flint_09 = flint_data[flint_data['year'] == '2009']['hg'].values
flint_26 = flint_data[flint_data['year'] == '2026']['hg'].values
u_stat_flint, p_val_flint = stats.mannwhitneyu(flint_09, flint_26, alternative='two-sided')
print(f"Mann-Whitney U (Flint Cr): U={u_stat_flint}, p-value={p_val_flint:.4f}")
