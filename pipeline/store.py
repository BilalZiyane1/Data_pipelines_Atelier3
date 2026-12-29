"""Étape 1 : la base des indicateurs, avec la couche propre de l'atelier 2 attachée en lecture seule."""
import tomllib
from pathlib import Path

import duckdb

CONFIG = tomllib.loads(Path("transform.toml").read_text(encoding="utf-8"))

def connect(database=None):
    out = Path(database or CONFIG["output"]["database"])
    out.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(out))
    con.execute(f"ATTACH '{CONFIG['input']['database']}' AS amont (READ_ONLY)")
    con.execute("CREATE SCHEMA IF NOT EXISTS travail")
    con.execute("CREATE SCHEMA IF NOT EXISTS publie")
    return con
