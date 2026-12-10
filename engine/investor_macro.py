"""Investor-flow and Google Finance FX ingestion.

KRX investor flow here is confirmed daily data from pykrx, not an intraday feed.
Google Finance is consumed only through a user-published Google Sheet CSV that
contains a GOOGLEFINANCE() formula result; no Google Finance page scraping.
"""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import pandas as pd
import requests
import streamlit as st
from pykrx import stock
from .config import _secret


@st.cache_data(ttl=1800, show_spinner=False)
def get_investor_flows(tickers, asof):
    end = datetime.strptime(asof, "%Y%m%d")
    start = (end - timedelta(days=18)).strftime("%Y%m%d")
    rows = []
    for ticker in tuple(tickers):
        code = str(ticker).zfill(6)
        try:
            frame = stock.get_market_trading_value_by_date(start, asof, code)
            if frame is None or frame.empty:
                continue
            frame = frame.tail(5)
            foreign_col = "외국인합계" if "외국인합계" in frame.columns else "외국인"
            inst_col = "기관합계" if "기관합계" in frame.columns else "기관"
            if foreign_col not in frame.columns or inst_col not in frame.columns:
                continue
            rows.append({
                "종목코드": code,
                "외국인 5일 순매수": int(pd.to_numeric(frame[foreign_col], errors="coerce").fillna(0).sum()),
                "기관 5일 순매수": int(pd.to_numeric(frame[inst_col], errors="coerce").fillna(0).sum()),
                "수급 기준일": pd.Timestamp(frame.index[-1]).strftime("%Y-%m-%d"),
            })
        except Exception:
            continue
    return pd.DataFrame(rows)


@st.cache_data(ttl=900, show_spinner=False)
def get_googlefinance_usdkrw():
    csv_url = str(_secret("GOOGLEFINANCE_CSV_URL", "") or "").strip()
    if not csv_url:
        return None
    if "docs.google.com" not in csv_url and "googleusercontent.com" not in csv_url:
        raise ValueError("GOOGLEFINANCE_CSV_URL은 Google Sheets 게시 CSV 주소여야 합니다.")
    response = requests.get(csv_url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
    response.raise_for_status()
    from io import StringIO
    frame = pd.read_csv(StringIO(response.text))
    if frame.empty:
        return None
    candidates = [c for c in frame.columns if str(c).strip().lower() in {"usdkrw", "환율", "rate", "price"}]
    if not candidates:
        candidates = [frame.columns[-1]]
    values = pd.to_numeric(frame[candidates[0]].astype(str).str.replace(",", ""), errors="coerce").dropna()
    if values.empty:
        return None
    return {"rate": float(values.iloc[-1]), "fetched_at": datetime.now(ZoneInfo("Asia/Seoul")).strftime("%Y-%m-%d %H:%M:%S KST")}
