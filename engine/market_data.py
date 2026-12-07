from datetime import datetime, timedelta
import hashlib
import numpy as np
import pandas as pd
import requests
import streamlit as st
from pykrx import stock
from .config import get_settings

def get_market_snapshot(asof=None, use_demo=False):
    if use_demo:
        return _demo_snapshot(), "데모 데이터(가상 종목·가격)"
    date = asof or datetime.now().strftime("%Y%m%d")
    for offset in range(0, 8):
        d = (datetime.strptime(date, "%Y%m%d") - timedelta(days=offset)).strftime("%Y%m%d")
        try:
            chunks = []
            for market in ["KOSPI", "KOSDAQ"]:
                df = stock.get_market_ohlcv_by_ticker(d, market=market)
                if df is None or df.empty:
                    continue
                df = df.reset_index()
                df = df.rename(columns={df.columns[0]:"ticker", "종가":"close", "등락률":"change_pct", "거래량":"volume", "거래대금":"trading_value"})
                df["market"] = market
                tickers = df["ticker"].astype(str).tolist()
                names = {t: stock.get_market_ticker_name(t) for t in tickers}
                df["name"] = df["ticker"].astype(str).map(names).fillna(df["ticker"].astype(str))
                for col in ["close","change_pct","volume","trading_value"]:
                    if col not in df: df[col] = 0
                chunks.append(df[["ticker","name","market","close","change_pct","volume","trading_value"]])
            if chunks:
                out = pd.concat(chunks, ignore_index=True)
                out["ticker"] = out["ticker"].astype(str).str.zfill(6)
                out = out[out["close"] > 0].sort_values("trading_value", ascending=False).reset_index(drop=True)
                return out, f"KRX 일별 데이터 기준일 {d}"
        except Exception:
            continue
    return pd.DataFrame(), "KRX 데이터를 가져오지 못했습니다."

def get_history(ticker, asof=None, use_demo=False):
    if use_demo:
        seed = int(hashlib.md5(str(ticker).encode()).hexdigest()[:8], 16)
        rng = np.random.default_rng(seed)
        dates = pd.bdate_range(end=pd.Timestamp.today().normalize(), periods=130)
        returns = rng.normal(0.001, 0.018, len(dates))
        close = 20000 * np.cumprod(1 + returns)
        volume = rng.integers(100000, 1800000, len(dates))
        return pd.DataFrame({"date":dates, "close":close, "volume":volume, "trading_value":close*volume})
    end = asof or datetime.now().strftime("%Y%m%d")
    start = (datetime.strptime(end,"%Y%m%d") - timedelta(days=230)).strftime("%Y%m%d")
    try:
        df = stock.get_market_ohlcv_by_date(start, end, ticker).reset_index()
        df = df.rename(columns={"날짜":"date","종가":"close","거래량":"volume","거래대금":"trading_value"})
        if "date" not in df: df = df.rename(columns={df.columns[0]:"date"})
        return df[["date","close","volume","trading_value"]].copy()
    except Exception:
        return pd.DataFrame()

def get_live_quotes(tickers):
    settings = get_settings()
    if not settings["kis_ready"]: return pd.DataFrame()
    token = _get_token(settings)
    rows = []
    for ticker in tickers:
        url = settings["kis_base_url"] + "/uapi/domestic-stock/v1/quotations/inquire-price"
        headers = {"authorization":f"Bearer {token}","appkey":settings["kis_app_key"],"appsecret":settings["kis_app_secret"],"tr_id":"FHKST01010100"}
        response = requests.get(url,headers=headers,params={"fid_cond_mrkt_div_code":"J","fid_input_iscd":str(ticker)},timeout=10)
        response.raise_for_status()
        body = response.json()
        if body.get("rt_cd") == "0":
            out = body.get("output",{})
            rows.append({"ticker":str(ticker),"live_price":float(out.get("stck_prpr",0) or 0),"live_change_pct":float(out.get("prdy_ctrt",0) or 0)})
    return pd.DataFrame(rows)

def _get_token(settings):
    return _token_cached(settings["kis_base_url"],settings["kis_app_key"],settings["kis_app_secret"])

@st.cache_data(ttl=72000, show_spinner=False)
def _token_cached(base, appkey, appsecret):
    response = requests.post(base+"/oauth2/tokenP",json={"grant_type":"client_credentials","appkey":appkey,"appsecret":appsecret},timeout=15)
    response.raise_for_status()
    return response.json()["access_token"]

def _demo_snapshot():
    names=["삼성전자","SK하이닉스","현대차","LG에너지솔루션","삼성바이오로직스","한미반도체","에코프로비엠","리가켐바이오","알테오젠","HLB","셀트리온","기아","NAVER","카카오","두산에너빌리티","레인보우로보틱스","HD현대일렉트릭","삼성중공업","에스엠","JYP Ent."]
    codes=["005930","000660","005380","373220","207940","042700","247540","141080","196170","028300","068270","000270","035420","035720","034020","277810","267260","010140","041510","035900"]
    rng=np.random.default_rng(42); rows=[]
    for i,(name,code) in enumerate(zip(names,codes)):
        rows.append({"ticker":code,"name":name,"market":"KOSPI" if i<6 or i in [11,12,13,14,17] else "KOSDAQ",
          "close":int(rng.integers(15000,250000)),"change_pct":round(float(rng.uniform(-2.5,5.5)),2),
          "volume":int(rng.integers(100000,5000000)),"trading_value":int(rng.integers(3000000000,150000000000))})
    return pd.DataFrame(rows).sort_values("trading_value",ascending=False).reset_index(drop=True)
