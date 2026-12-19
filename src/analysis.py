#%%
import pandas as pd
import sqlite3
import numpy as np
import statsmodels.formula.api as smf

DB_PATH = "data/missions_points.db"

def load_data(db_path):
    conn = sqlite3.connect(db_path)
    missions_points_df = pd.read_sql("""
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
    return missions_points_df

#%%
def add_paired_difference(df):
    df["d"] = np.log(df["err_v2"]) - np.log(df["err_v1"])
    return df

#%%
if __name__ == "__main__":
    missions_points_df = load_data(DB_PATH)
    missions_points_df = add_paired_difference(missions_points_df)
    print(missions_points_df.groupby(missions_points_df["terrain"] == "forest")["d"].mean())
    missions_points_df["forest_dummy"] = (missions_points_df["terrain"] == "forest").astype(int)
    model = smf.ols("d ~ forest_dummy", data = missions_points_df).fit()
    model_cluster = smf.ols("d ~ forest_dummy", data = missions_points_df).fit(cov_type="cluster", cov_kwds={"groups": missions_points_df["mission_id"]})
    print(model.bse)
    print(model_cluster.bse)
    print(model_cluster.bse / model.bse)
    result = model_cluster.t_test("Intercept + forest_dummy = 0")
    result.conf_int()
    model_cluster2 = smf.ols("d ~ forest_dummy + C(lighting, Treatment(reference='bright')) + np.log(altitude_m / 300)", data = missions_points_df).fit(cov_type="cluster", cov_kwds={"groups": missions_points_df["mission_id"]})
    print(model_cluster2.summary())
# %%
