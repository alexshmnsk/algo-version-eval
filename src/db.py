# %%
from pathlib import Path
import sqlite3

import numpy as np

from simulate import (
    SEED, N_MISSIONS, simulate_missions, simulate_points, simulate_errors
)

DB_PATH = "data/missions_points.db"
SCHEMA_PATH = "sql/schema.sql"

def create_database(db_path, schema_path):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    Path(db_path).unlink(missing_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    schema_sql = Path(schema_path).read_text()
    conn.executescript(schema_sql)
    return conn

def save_data(conn, missions, points):
    missions_db = missions[["mission_id", "terrain", "altitude_m", "lighting"]]
    points_db = points[["mission_id", "point_id", "err_v1", "err_v2"]]
    missions_db.to_sql("missions", conn, if_exists="append", index=False)
    points_db.to_sql("points", conn, if_exists="append", index=False)
    conn.commit()

if __name__ == "__main__":
    rng = np.random.default_rng(SEED)
    missions = simulate_missions(rng, N_MISSIONS)
    points = simulate_points(missions)
    points = simulate_errors(rng, missions, points)

    conn = create_database(DB_PATH, SCHEMA_PATH)
    save_data(conn, missions, points)
    
    print(conn.execute("SELECT COUNT(*) FROM missions").fetchone())
    print(conn.execute("SELECT COUNT(*) FROM points").fetchone())
    conn.close()    
# %%
