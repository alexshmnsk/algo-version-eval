# %%
import numpy as np
import pandas as pd

SEED = 120
N_MISSIONS = 150
ALTITUDE_RANGE_M = (300, 1000)
TERRAIN = ["forest", "meadow", "steppe"]
LIGHTING = ["bright", "medium", "dim"]
POINTS_RANGE = (5, 30)

def simulate_missions(rng, n):
    missions = pd.DataFrame({
        "mission_id": [f"M_{i:03d}" for i in range (1, n + 1)],
        "terrain": rng.choice(TERRAIN, size=n),
        "altitude_m": np.round(rng.uniform(ALTITUDE_RANGE_M[0], ALTITUDE_RANGE_M[1], size=n), 1),
        "lighting": rng.choice(LIGHTING, size=n),
        "num_points": rng.integers(POINTS_RANGE[0], POINTS_RANGE[1], endpoint= True, size=n),
    })
    return missions

def simulate_points(missions):
    idx = missions.index.repeat(missions["num_points"])
    points = missions.loc[idx].reset_index(drop=True)
    points["point_id"] = points.groupby("mission_id").cumcount() + 1
    return points

rng = np.random.default_rng(SEED)
n = N_MISSIONS

missions = simulate_missions(rng, n)
points = simulate_points(missions)

print(missions["altitude_m"].min())
print(missions["altitude_m"].max())
print(missions.head())
print(missions["num_points"].sum())
print(missions["num_points"].head())

print(points[points["mission_id"] == "M_001"])
print(len(points) == missions["num_points"].sum())
# %%
