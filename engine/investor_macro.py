"""Investor-flow ingestion. KRX data is confirmed daily data, not an intraday feed."""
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


@st.cache_data(ttl=1800, show_spinner=False)
def get_investor_flow_history(tickers, asof, days=20):
    """Return daily foreign/institution net-buy totals across the requested tickers."""
    end = datetime.strptime(asof, "%Y%m%d")
    start = (end - timedelta(days=60)).strftime("%Y%m%d")
    daily_rows = []
    for ticker in tuple(tickers):
        code = str(ticker).zfill(6)
        try:
            frame = stock.get_market_trading_value_by_date(start, asof, code)
            if frame is None or frame.empty:
                continue
            foreign_col = "외국인합계" if "외국인합계" in frame.columns else "외국인"
            inst_col = "기관합계" if "기관합계" in frame.columns else "기관"
            if foreign_col not in frame.columns or inst_col not in frame.columns:
                continue
            frame = frame.tail(int(days))
            for date, row in frame.iterrows():
                daily_rows.append({
                    "일자": pd.Timestamp(date).strftime("%Y-%m-%d"),
                    "외국인 순매수(억원)": pd.to_numeric(row[foreign_col], errors="coerce"),
                    "기관 순매수(억원)": pd.to_numeric(row[inst_col], errors="coerce"),
                })
        except Exception:
            continue
    if not daily_rows:
        return pd.DataFrame(columns=["일자", "외국인 순매수(억원)", "기관 순매수(억원)"])
    result = pd.DataFrame(daily_rows).groupby("일자", as_index=False)[
        ["외국인 순매수(억원)", "기관 순매수(억원)"]
    ].sum()
    result["외국인 순매수(억원)"] = result["외국인 순매수(억원)"] / 100000000
    result["기관 순매수(억원)"] = result["기관 순매수(억원)"] / 100000000
    return result.sort_values("일자").reset_index(drop=True)
