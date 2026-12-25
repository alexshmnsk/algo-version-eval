# %%
from analysis import DB_PATH, load_data, prepare_df, fit_clustered

import numpy as np
import matplotlib.pyplot as plt 
from matplotlib.ticker import PercentFormatter

if __name__ == "__main__":
    df = load_data(DB_PATH)
    df = prepare_df(df)
    model = fit_clustered("d ~ C(terrain) - 1", df)
    ci = model.conf_int()
    reduction = 1 - np.exp(model.params)
    reduction_low = 1 - np.exp(ci[1])
    reduction_high = 1 - np.exp(ci[0])
    print(reduction["C(terrain)[forest]"])
    print(reduction_low["C(terrain)[forest]"])
    print(reduction_high["C(terrain)[forest]"])
    fig, ax = plt.subplots()          # create fig and axes (ax)
    ax.errorbar(["forest", "meadow", "steppe"], reduction, yerr=[reduction-reduction_low,reduction_high-reduction], fmt="o")  # points and CI
    ax.axhline(0.10, linestyle="--", label="10% threshold")  # horizontal threshold
    ax.axhline(0, linestyle="--", color = "gray", linewidth = 0.8)
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.set_ylabel("Error reduction, v2 vs v1")
    ax.set_title("v2 error reduction by terrain (95% CI)")
    ax.legend()
    fig.savefig("reports/reduction_by_terrain.png")


# %%
