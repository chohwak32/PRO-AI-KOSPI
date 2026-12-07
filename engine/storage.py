import sqlite3
from pathlib import Path
import pandas as pd
DB=Path(__file__).resolve().parents[1]/"database"/"stock_ai.db"

def _conn():
    DB.parent.mkdir(parents=True,exist_ok=True)
    return sqlite3.connect(DB,timeout=20)

def init_db():
    with _conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS recommendations(
          id INTEGER PRIMARY KEY AUTOINCREMENT,created_at TEXT DEFAULT CURRENT_TIMESTAMP,
          ticker TEXT,name TEXT,market TEXT,score REAL,signal TEXT,close REAL,reason TEXT)""")
        c.execute("CREATE INDEX IF NOT EXISTS idx_rec_created ON recommendations(created_at)")

def save_recommendations(df):
    if df is None or df.empty:return
    with _conn() as c:
        for _,r in df.iterrows():
            c.execute("INSERT INTO recommendations(ticker,name,market,score,signal,close,reason) VALUES(?,?,?,?,?,?,?)",
              (str(r["ticker"]),str(r["name"]),str(r["market"]),float(r["score"]),str(r["signal"]),float(r["close"]),str(r["reason"])))

def save_snapshot(df): return

def load_latest_recommendations(limit=300):
    with _conn() as c:
        return pd.read_sql_query("""SELECT created_at AS '기록 시각',ticker AS '종목코드',name AS '종목명',
          market AS '시장',score AS 'AI 점수',signal AS '분석 신호',close AS '기준 가격',reason AS '분석 근거'
          FROM recommendations ORDER BY id DESC LIMIT ?""",c,params=(limit,))
