import numpy as np
import pandas as pd

rng = np.random.default_rng(120)
n = 150

missions = pd.DataFrame({
    "mission_id": [f"M_{i:03d}" for i in range (1, n + 1)],
    "terrain": rng.choice(["forest", "meadow", "steppe"], size = n),
    "altitude_m": np.round(rng.uniform(60, 150, size = n), 1),
    "lighting": rng.choice(["bright", "medium", "dim"], size = n),
    "num_points": rng.integers(5, 31, size = n),
})

print(missions.head())
print(missions["terrain"].value_counts())