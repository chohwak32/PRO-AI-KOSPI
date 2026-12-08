from datetime import datetime, timedelta
import hashlib
import os
import numpy as np
import pandas as pd
import requests
import streamlit as st
from .config import get_settings

# pykrx reads KRX credentials during module import, so expose Streamlit Secrets
# to the process environment before importing pykrx.
try:
    _krx_id = st.secrets.get("KRX_ID", os.getenv("KRX_ID", ""))
    _krx_pw = st.secrets.get("KRX_PW", os.getenv("KRX_PW", ""))
except Exception:
    _krx_id = os.getenv("KRX_ID", "")
    _krx_pw = os.getenv("KRX_PW", "")
if _krx_id:
    os.environ["KRX_ID"] = str(_krx_id)
if _krx_pw:
    os.environ["KRX_PW"] = str(_krx_pw)

import pykrx
from pykrx import stock

def get_market_snapshot(asof=None, use_demo=False):
    if use_demo:
        return _demo_snapshot(), "데모 데이터(가상 종목·가격)"
    settings = get_settings()
    if not settings.get("krx_ready"):
        return pd.DataFrame(), "KRX 로그인 정보가 없습니다. Streamlit Cloud Secrets에 KRX_ID와 KRX_PW를 등록해 주세요. (data.krx.co.kr 회원 계정)"
    errors = []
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
        except Exception as exc:
            errors.append(f"{type(exc).__name__}: {str(exc)[:220]}")
            continue
    detail = " | ".join(errors[-2:]) if errors else "응답 데이터가 비어 있습니다."
    version = str(getattr(pykrx, "version", getattr(pykrx, "__version__", "확인 불가")))
    return pd.DataFrame(), (
        f"KRX 데이터 조회 실패 (pykrx {version}). 마지막 오류: {detail} "
        "확인 사항: Streamlit Cloud 재배포가 완료됐는지, KRX_ID/KRX_PW가 정확한지, "
        "KRX 정보데이터시스템(data.krx.co.kr)에서 로그인 후 데이터마켓플레이스가 열리는지 확인해 주세요. "
        "클라우드 서버 IP가 KRX에서 차단된 경우에도 같은 KeyError가 발생할 수 있습니다."
    )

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

@st.cache_data(ttl=10, show_spinner=False)
def get_live_quotes(tickers):
    """Fetch current domestic stock quote snapshots from Korea Investment Open API."""
    import time

    settings = get_settings()
    if not settings["kis_ready"]:
        raise RuntimeError("KIS_APP_KEY 또는 KIS_APP_SECRET이 Streamlit Secrets에서 확인되지 않습니다.")

    token = _get_token(settings)
    rows = []
    errors = []
    for ticker in tickers:
        code = str(ticker).strip().zfill(6)
        url = settings["kis_base_url"] + "/uapi/domestic-stock/v1/quotations/inquire-price"
        headers = {
            "Content-Type": "application/json; charset=utf-8",
            "authorization": f"Bearer {token}",
            "appkey": settings["kis_app_key"],
            "appsecret": settings["kis_app_secret"],
            "tr_id": "FHKST01010100",
            "custtype": "P",
        }
        params = {
            "fid_cond_mrkt_div_code": "J",
            "fid_input_iscd": code,
        }
        try:
            body = {}
            # Retry once with a freshly issued token for HTTP or KIS token-expiry errors.
            for attempt in range(2):
                response = requests.get(url, headers=headers, params=params, timeout=10)
                if response.status_code == 401 and attempt == 0:
                    _token_cached.clear()
                    token = _get_token(settings)
                    headers["authorization"] = f"Bearer {token}"
                    continue
                response.raise_for_status()
                body = response.json()
                if body.get("rt_cd") == "0":
                    break
                if str(body.get("msg_cd", "")) == "EGW00123" and attempt == 0:
                    _token_cached.clear()
                    token = _get_token(settings)
                    headers["authorization"] = f"Bearer {token}"
                    continue
                break

            if body.get("rt_cd") != "0":
                errors.append(f"{code}: {body.get('msg_cd','')} {body.get('msg1','KIS API 오류')}")
                continue

            out = body.get("output") or {}
            price = float(out.get("stck_prpr") or 0)
            if price <= 0:
                errors.append(f"{code}: 현재가 필드가 비어 있습니다.")
                continue
            rows.append({
                "ticker": code,
                "live_price": price,
                "live_change": float(out.get("prdy_vrss") or 0),
                "live_change_pct": float(out.get("prdy_ctrt") or 0),
                "live_open": float(out.get("stck_oprc") or 0),
                "live_high": float(out.get("stck_hgpr") or 0),
                "live_low": float(out.get("stck_lwpr") or 0),
                "live_volume": int(float(out.get("acml_vol") or 0)),
                "live_trade_time": str(out.get("stck_cntg_hour") or ""),
                "live_market_date": str(out.get("stck_bsop_date") or ""),
                "live_source": "한국투자증권 Open API",
            })
            # Keep sequential calls below the usual per-second request ceiling.
            time.sleep(0.05)
        except Exception as exc:
            errors.append(f"{code}: {type(exc).__name__}: {str(exc)[:180]}")

    result = pd.DataFrame(rows)
    if result.empty and errors:
        raise RuntimeError("KIS 시세 조회 실패: " + " | ".join(errors[:4]))
    if errors and not result.empty:
        result.attrs["errors"] = errors
    return result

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
