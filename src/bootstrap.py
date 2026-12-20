#%%
from analysis import DB_PATH, load_data, prepare_df
import pandas as pd
import numpy as np
import sqlite3

BOOT_SEED = 2026
N_BOOT = 1000

def bootstrap_estimates(df, rng, n_boot):
    unique = df["mission_id"].unique()
    estimates = []
    for i in range(n_boot):
        sampled_unique = rng.choice(unique, size=len(unique), replace=True)
        sampled_unique = pd.DataFrame({"mission_id": sampled_unique}) 
        df_new = pd.merge(sampled_unique, df, on="mission_id", how="left")
        estimate = df_new.loc[df_new["terrain"] == "forest", "d"].mean()
        estimates.append(estimate)
    return estimates

if __name__ == "__main__":
    df = load_data(DB_PATH)
    df = prepare_df(df)
    rng = np.random.default_rng(BOOT_SEED)
    estimates = bootstrap_estimates(df, rng, N_BOOT)
    log_low, log_high = np.percentile(estimates, [2.5, 97.5])
    reduction_low = 1 - np.exp(log_high)
    reduction_high = 1 - np.exp(log_low)
    print(f"Bootstrap SE (log scale): {np.std(estimates):.4f}")
    print(f"Bootstrap reduction in forest: {reduction_low:.1%} to {reduction_high:.1%}")
