# %%
import numpy as np
import pandas as pd

SEED = 120
N_MISSIONS = 150
ALTITUDE_RANGE_M = (300, 1000)
TERRAIN = ["forest", "meadow", "steppe"]
LIGHTING = ["bright", "medium", "dim"]
POINTS_RANGE = (5, 30)
SIGMA_U = 0.25
SIGMA_W = 0.05
SIGMA_E = 0.30
SIGMA_EPS = 0.10
BASE_ERROR = 0.13
TERRAIN_MULT = {"steppe": 1.00, "meadow": 1.07, "forest": 1.25}
LIGHTING_MULT = {"bright": 1.00, "medium": 1.10, "dim": 1.17}
V2_OUT_FOREST = 1.05
V2_ADD_FOREST = 0.75

def simulate_missions(rng, n):
    missions = pd.DataFrame({
        "mission_id": [f"M_{i:03d}" for i in range(1, n + 1)],
        "terrain": rng.choice(TERRAIN, size=n),
        "altitude_m": np.round(rng.uniform(ALTITUDE_RANGE_M[0], ALTITUDE_RANGE_M[1], size=n), 1),
        "lighting": rng.choice(LIGHTING, size=n),
        "num_points": rng.integers(POINTS_RANGE[0], POINTS_RANGE[1], endpoint=True, size=n),
    })
    return missions

def simulate_points(missions):
    idx = missions.index.repeat(missions["num_points"])
    points = missions.loc[idx].reset_index(drop=True)
    points["point_id"] = points.groupby("mission_id").cumcount() + 1
    return points

def simulate_errors(rng, missions, points):
    # random mission-level effects
    u = pd.Series(rng.normal(0, SIGMA_U, size=len(missions)), index=missions["mission_id"])
    points["u_m"] = points["mission_id"].map(u)
    w = pd.Series(rng.normal(0, SIGMA_W, size=len(missions)), index=missions["mission_id"])
    points["w_m"] = points["mission_id"].map(w)
    # random point-level effects
    points["e_p"] = rng.normal(0, SIGMA_E, size=len(points))
    # random version-level noise
    points["eps_v1"] = rng.normal(0, SIGMA_EPS, size=len(points))
    points["eps_v2"] = rng.normal(0, SIGMA_EPS, size=len(points))
    # common part for both versions
    points["log_base"] = (np.log(BASE_ERROR) + np.log(points["altitude_m"] / 300)
                          + np.log(TERRAIN_MULT["forest"]) * (points["terrain"] == "forest")
                          + np.log(TERRAIN_MULT["meadow"]) * (points["terrain"] == "meadow")
                          + np.log(LIGHTING_MULT["medium"]) * (points["lighting"] == "medium")
                          + np.log(LIGHTING_MULT["dim"]) * (points["lighting"] == "dim")
                          + points["u_m"] + points["e_p"])
    # add version noise
    points["log_err_v1"] = (points["log_base"] + points["eps_v1"])
    # add v2 effect and version noise
    points["log_err_v2"] = (points["log_base"]
                             + np.log(V2_OUT_FOREST)
                             + np.log(V2_ADD_FOREST) * (points["terrain"] == "forest")
                             + points["w_m"] 
                             + points["eps_v2"])
    # convert to meters
    points["err_v1"] = np.exp(points["log_err_v1"])
    points["err_v2"] = np.exp(points["log_err_v2"])
    return points

def simulate_df(rng):
    n = N_MISSIONS
    missions = simulate_missions(rng, n)
    points = simulate_points(missions)
    points = simulate_errors(rng, missions, points)
    return points

if __name__ == "__main__":
    rng = np.random.default_rng(SEED)
    points = simulate_df(rng)
    print(points.shape)
# %%
