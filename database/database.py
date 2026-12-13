import sqlite3
import pandas as pd
from config.settings import DB_PATH
def query(sql, params=(), db_path=DB_PATH):
    con=sqlite3.connect(db_path)
    try: return pd.read_sql_query(sql,con,params=params)
    finally: con.close()
