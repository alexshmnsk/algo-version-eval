# %%
from analysis import DB_PATH, load_data, prepare_df, fit_clustered
from validation import coverage

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

if __name__ == "__main__":
    # Figure 1: error reduction by terrain
    df = load_data(DB_PATH)
    df = prepare_df(df)
    model = fit_clustered("d ~ C(terrain) - 1", df)
    ci = model.conf_int()
    reduction = 1 - np.exp(model.params)
    reduction_low = 1 - np.exp(ci[1])
    reduction_high = 1 - np.exp(ci[0])

    fig, ax = plt.subplots()
    ax.errorbar(["forest", "meadow", "steppe"], reduction,
                yerr=[reduction - reduction_low, reduction_high - reduction], fmt="o")
    ax.axhline(0.10, linestyle="--", label="10% threshold")
    ax.axhline(0, color="gray", linewidth=0.8)
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.set_ylabel("Error reduction, v2 vs v1")
    ax.set_title("v2 error reduction by terrain (95% CI)")
    ax.legend()
    fig.savefig("reports/reduction_by_terrain.png")

    # Figure 2: coverage of 95% CI, naive vs clustered SE
    val_df = pd.read_csv("data/validation_results.csv")
    coverage_naive = coverage(val_df, "se_naive")
    coverage_cluster = coverage(val_df, "se_cluster")

    fig, ax = plt.subplots()
    bars = ax.bar(["Naive SE", "Clustered SE"], [coverage_naive, coverage_cluster])
    ax.bar_label(bars, labels=[f"{coverage_naive:.1%}", f"{coverage_cluster:.1%}"])
    ax.axhline(0.95, linestyle="--", label="nominal 95%")
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.set_ylim(0, 1)
    ax.set_ylabel("Coverage of 95% CI")
    ax.set_title("CI coverage across 500 simulated datasets")
    ax.legend()
    fig.savefig("reports/coverage_comparison.png")
# %%