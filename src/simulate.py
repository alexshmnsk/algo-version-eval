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

rng = np.random.default_rng(SEED)
n = N_MISSIONS

missions = simulate_missions(rng, n)

print(missions["altitude_m"].min())
print(missions["altitude_m"].max())
print(missions.head())

def simulate_points(missions):
    idx = missions.index.repeat(missions["num_points"])
    points = missions.loc[idx].reset_index(drop=True)
    return points