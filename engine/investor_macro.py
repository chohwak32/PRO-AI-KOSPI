"""Investor-flow and Google Finance FX ingestion.

KRX investor flow here is confirmed daily data from pykrx, not an intraday feed.
Google Finance is consumed only through a user-published Google Sheet CSV that
contains a GOOGLEFINANCE() formula result; no Google Finance page scraping.
"""
from datetime import datetime, timedelta
import pandas as pd
import streamlit as st
from pykrx import stock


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
