# %%
import pandas as pd
import sqlite3
import numpy as np
import statsmodels.formula.api as smf

DB_PATH = "data/missions_points.db"
MAIN_FORMULA = "d ~ forest_dummy"
MODIFIERS_FORMULA = "d ~ forest_dummy + C(lighting) + np.log(altitude_m / 300)"
MIN_REDUCTION = 0.10

def load_data(db_path):
    conn = sqlite3.connect(db_path)
    df = pd.read_sql("""
        SELECT points.mission_id, 
               points.point_id, 
               points.err_v1, 
               points.err_v2,
               missions.terrain, 
               missions.altitude_m, 
               missions.lighting
        FROM points JOIN missions ON points.mission_id = missions.mission_id
    """, conn)
    conn.close()
    return df

# %%
def prepare_df(df):
    df["d"] = np.log(df["err_v2"]) - np.log(df["err_v1"])
    df["forest_dummy"] = (df["terrain"] == "forest").astype(int)
    return df

# %%
def fit_clustered(formula, df):
    model_cluster = smf.ols(formula, data=df).fit(cov_type="cluster", cov_kwds={"groups": df["mission_id"]})
    return model_cluster

def decision_rule(model):
    result = model.t_test("Intercept + forest_dummy = 0")
    log_low, log_high = result.conf_int()[0]
    reduction_low = 1 - np.exp(log_high)
    reduction_high = 1 - np.exp(log_low)
    print(f"Reduction in forest: {reduction_low:.1%} to {reduction_high:.1%}")
    if reduction_low >= MIN_REDUCTION:
        decision = "adopt v2" 
    else: 
        decision = "keep v1"
    print(f"Decision: {decision}")
    return decision

if __name__ == "__main__":
    df = load_data(DB_PATH)
    df = prepare_df(df)
    model = smf.ols(MAIN_FORMULA, data=df).fit()
    model_cluster1 = fit_clustered(MAIN_FORMULA, df)
    decision = decision_rule(model_cluster1)
    print(model.bse)
    print(model_cluster1.bse)
    print(model_cluster1.bse / model.bse)
    model_cluster2 = fit_clustered(MODIFIERS_FORMULA, df)
    print(model_cluster2.summary())
# %%
