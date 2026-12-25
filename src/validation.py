# %%
from simulate import V2_OUT_FOREST, V2_ADD_FOREST, simulate_df
from analysis import MAIN_FORMULA, MODIFIERS_FORMULA, MIN_REDUCTION, prepare_df, fit_clustered

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

N_SIMS = 500
TRUE_EFFECT = np.log(V2_OUT_FOREST) + np.log(V2_ADD_FOREST)

def run_one(seed):
    rng = np.random.default_rng(seed)
    points = simulate_df(rng)
    points = prepare_df(points)
    model = smf.ols(MAIN_FORMULA, data=points).fit()
    model_cluster = fit_clustered(MAIN_FORMULA, points)
    result_naive = model.t_test("Intercept + forest_dummy = 0")
    estimate = result_naive.effect[0]
    se_naive = result_naive.sd[0][0]
    result_cluster = model_cluster.t_test("Intercept + forest_dummy = 0")
    se_cluster = result_cluster.sd[0][0]
    model_mod_cluster = fit_clustered(MODIFIERS_FORMULA, points)
    light_m_pval = model_mod_cluster.pvalues["C(lighting)[T.medium]"]
    light_d_pval = model_mod_cluster.pvalues["C(lighting)[T.dim]"]
    alt_pval = model_mod_cluster.pvalues["np.log(altitude_m / 300)"]
    return estimate, se_naive, se_cluster, light_m_pval, light_d_pval, alt_pval


if __name__ == "__main__":
    results = []
    for i in range(N_SIMS):
        result = run_one(i)
        results.append(result)    
    results_df = pd.DataFrame(results, columns=["estimate", "se_naive", "se_cluster", 
                                                "p_lig_medium", "p_lig_dim", "p_altitude"])
    low_naive = results_df["estimate"] - 1.96 * results_df["se_naive"]
    high_naive = results_df["estimate"] + 1.96 * results_df["se_naive"]
    low_cluster = results_df["estimate"] - 1.96 * results_df["se_cluster"]
    high_cluster = results_df["estimate"] + 1.96 * results_df["se_cluster"]
    covered_naive = (TRUE_EFFECT >= low_naive) & (TRUE_EFFECT <= high_naive)
    covered_cluster = (TRUE_EFFECT >= low_cluster) & (TRUE_EFFECT <= high_cluster)
    reduction_low = 1 - np.exp(high_cluster)
    adopt = (reduction_low >= MIN_REDUCTION)
    sgnf_medium = (results_df["p_lig_medium"] < 0.05) 
    sgnf_dim = (results_df["p_lig_dim"] < 0.05)
    sgnf_alt = (results_df["p_altitude"] < 0.05)
    print(f"Mean estimate: {results_df['estimate'].mean():.4f}, True effect: {TRUE_EFFECT:.4f}")
    print(f"Mean clustered SE: {results_df['se_cluster'].mean():.4f}")
    print(f"True SE (SD of estimates): {results_df['estimate'].std():.4f}")
    print(f"Coverage (naive SE): {covered_naive.mean():.1%}")
    print(f"Coverage (clustered SE): {covered_cluster.mean():.1%}")
    print(f"Power: {adopt.mean():.1%}")
    print(f"Share of false positive medium lighting: {sgnf_medium.mean():.1%}")
    print(f"Share of false positive dim lighting: {sgnf_dim.mean():.1%}")
    print(f"Share of false positive altitude: {sgnf_alt.mean():.1%}")
    print(f"At least one false positive (of 3 conditions): {(sgnf_medium | sgnf_dim | sgnf_alt).mean():.1%}")
# %%