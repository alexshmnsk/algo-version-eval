# %%
import pandas as pd
import sqlite3

conn = sqlite3.connect("data/missions_points.db")
pd.read_sql("SELECT * FROM missions LIMIT 5", conn)
# %%
pd.read_sql("""
    SELECT terrain, COUNT(*) AS missions_by_terrain
    FROM missions
    GROUP BY terrain
""", conn)
# %%
pd.read_sql("""
    SELECT AVG(err_v1) AS v1_avg_pos_error, 
           AVG(err_v2) AS v2_avg_pos_error
    FROM points
""", conn)
# %%
pd.read_sql("""
    SELECT terrain,
           AVG(err_v1) as v1_avg_pos_error,
           AVG(err_v2) as v2_avg_pos_error
    FROM points JOIN missions ON points.mission_id = missions.mission_id
    GROUP BY terrain
""", conn)
# %%
