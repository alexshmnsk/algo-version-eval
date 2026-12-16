CREATE TABLE missions (
    mission_id TEXT PRIMARY KEY NOT NULL,
    terrain TEXT NOT NULL,
    altitude_m REAL NOT NULL,
    lighting TEXT NOT NULL
);

CREATE TABLE check_points (
    mission_id TEXT NOT NULL,
    point_id INTEGER NOT NULL,
    err_v1 REAL NOT NULL,
    err_v2 REAL NOT NULL,
    PRIMARY KEY (mission_id, point_id),
    FOREIGN KEY (mission_id) REFERENCES missions (mission_id)
);