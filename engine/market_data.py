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
    os.environ["KRX_ID"] = str(_krx_id).strip()
if _krx_pw:
    os.environ["KRX_PW"] = str(_krx_pw).strip()

import pykrx
from pykrx import stock


def _fdr_snapshot(asof=None):
    """Fallback universe/quote snapshot using FinanceDataReader's cached KRX listing."""
    import FinanceDataReader as fdr

    listing = fdr.StockListing("KRX")
    if listing is None or listing.empty:
        raise RuntimeError("FinanceDataReader KRX 종목 목록이 비어 있습니다.")

    frame = listing.copy()
    aliases = {
        "Code": "ticker", "Symbol": "ticker", "Name": "name",
        "Market": "market", "Close": "close", "Volume": "volume",
        "Amount": "trading_value", "Marcap": "market_cap",
        "ChagesRatio": "change_pct", "ChangesRatio": "change_pct",
        "ChangeRate": "change_pct", "Change": "change",
    }
    frame = frame.rename(columns={k: v for k, v in aliases.items() if k in frame.columns})
    required = {"ticker", "name", "market", "close", "volume"}
    missing = required - set(frame.columns)
    if missing:
        raise RuntimeError("FinanceDataReader 종목 목록 필수 컬럼 누락: " + ", ".join(sorted(missing)))

    frame["ticker"] = frame["ticker"].astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(6)
    frame["close"] = pd.to_numeric(frame["close"], errors="coerce")
    frame["volume"] = pd.to_numeric(frame["volume"], errors="coerce").fillna(0)
    if "trading_value" not in frame:
        frame["trading_value"] = frame["close"] * frame["volume"]
    frame["trading_value"] = pd.to_numeric(frame["trading_value"], errors="coerce").fillna(0)
    if "change_pct" not in frame:
        frame["change_pct"] = 0.0
    frame["change_pct"] = pd.to_numeric(frame["change_pct"], errors="coerce").fillna(0.0)
    frame["market"] = frame["market"].astype(str).str.upper()
    frame = frame[frame["market"].isin(["KOSPI", "KOSDAQ"])]
    frame = frame.dropna(subset=["close"])
    frame = frame[frame["close"] > 0]
    frame = frame[["ticker", "name", "market", "close", "change_pct", "volume", "trading_value"]]
    if frame.empty:
        raise RuntimeError("FinanceDataReader에서 분석 가능한 KOSPI/KOSDAQ 종목이 없습니다.")
    frame = frame.sort_values("trading_value", ascending=False).reset_index(drop=True)
    return frame, "대체 데이터(FinanceDataReader 종목목록 · 네이버 시세)"


def _fdr_history(ticker, start, end):
    import FinanceDataReader as fdr

    frame = fdr.DataReader(str(ticker).zfill(6), start, end)
    if frame is None or frame.empty:
        return pd.DataFrame()
    frame = frame.copy()
    frame.index.name = "date"
    frame = frame.reset_index()
    aliases = {
        "Date": "date", "Close": "close", "Volume": "volume",
        "Amount": "trading_value", "Change": "change",
    }
    frame = frame.rename(columns={k: v for k, v in aliases.items() if k in frame.columns})
    if "date" not in frame:
        frame = frame.rename(columns={frame.columns[0]: "date"})
    if "close" not in frame or "volume" not in frame:
        return pd.DataFrame()
    frame["close"] = pd.to_numeric(frame["close"], errors="coerce")
    frame["volume"] = pd.to_numeric(frame["volume"], errors="coerce").fillna(0)
    if "trading_value" not in frame:
        frame["trading_value"] = frame["close"] * frame["volume"]
    frame["trading_value"] = pd.to_numeric(frame["trading_value"], errors="coerce").fillna(0)
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    return frame[["date", "close", "volume", "trading_value"]].dropna(subset=["date", "close"]).reset_index(drop=True)


@st.cache_data(ttl=300, show_spinner=False, max_entries=16)
def get_market_snapshot(asof=None, use_demo=False):
    if use_demo:
        return _demo_snapshot(), "데모 데이터(가상 종목·가격)"
    settings = get_settings()
    # Try the public pykrx daily market-data endpoint first. KRX_ID/KRX_PW
    # are not required for this path; fall back only if the endpoint fails.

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
                    if col not in df:
                        df[col] = 0
                chunks.append(df[["ticker","name","market","close","change_pct","volume","trading_value"]])
            if chunks:
                out = pd.concat(chunks, ignore_index=True)
                out["ticker"] = out["ticker"].astype(str).str.zfill(6)
                out = out[out["close"] > 0].sort_values("trading_value", ascending=False).reset_index(drop=True)
                if not out.empty:
                    return out, f"KRX 일별 데이터 기준일 {d}"
        except Exception as exc:
            errors.append(f"{type(exc).__name__}: {str(exc)[:220]}")
            continue

    # KRX login/session errors should not stop the entire analysis.
    try:
        fallback, fallback_note = _fdr_snapshot(asof)
        detail = " | ".join(errors[-2:]) if errors else "KRX 응답 데이터가 비어 있습니다."
        return fallback, f"{fallback_note} · KRX 조회 실패 후 자동 전환 ({detail[:180]})"
    except Exception as exc:
        errors.append(f"대체 데이터 {type(exc).__name__}: {str(exc)[:180]}")
    detail = " | ".join(errors[-3:]) if errors else "응답 데이터가 비어 있습니다."
    version = str(getattr(pykrx, "version", getattr(pykrx, "__version__", "확인 불가")))
    return pd.DataFrame(), (
        f"KRX 및 대체 데이터 조회 실패 (pykrx {version}). 오류: {detail} "
        "Streamlit Cloud 로그와 외부 데이터 공급원 연결 상태를 확인해 주세요."
    )


@st.cache_data(ttl=1800, show_spinner=False, max_entries=500)
def get_history(ticker, asof=None, use_demo=False):
    """Load at least 25 valid daily bars, trying pykrx then FinanceDataReader."""
    if use_demo:
        seed = int(hashlib.md5(str(ticker).encode()).hexdigest()[:8], 16)
        rng = np.random.default_rng(seed)
        dates = pd.bdate_range(end=pd.Timestamp.today().normalize(), periods=130)
        returns = rng.normal(0.001, 0.018, len(dates))
        close = 20000 * np.cumprod(1 + returns)
        volume = rng.integers(100000, 1800000, len(dates))
        return pd.DataFrame({"date":dates, "close":close, "volume":volume, "trading_value":close*volume})

    end_date = asof or datetime.now().strftime("%Y%m%d")
    start_date = (datetime.strptime(end_date, "%Y%m%d") - timedelta(days=260)).strftime("%Y%m%d")
    code = str(ticker).strip().zfill(6)
    errors = []

    try:
        raw = stock.get_market_ohlcv_by_date(start_date, end_date, code)
        if raw is not None and not raw.empty:
            df = raw.reset_index().rename(columns={
                "날짜":"date", "종가":"close", "거래량":"volume", "거래대금":"trading_value",
                "Date":"date", "Close":"close", "Volume":"volume", "Amount":"trading_value",
            })
            if "date" not in df.columns:
                df = df.rename(columns={df.columns[0]:"date"})
            if "close" in df.columns and "volume" in df.columns:
                if "trading_value" not in df.columns:
                    df["trading_value"] = pd.to_numeric(df["close"], errors="coerce") * pd.to_numeric(df["volume"], errors="coerce")
                df["date"] = pd.to_datetime(df["date"], errors="coerce")
                for col in ("close", "volume", "trading_value"):
                    df[col] = pd.to_numeric(df[col], errors="coerce")
                result = df[["date","close","volume","trading_value"]].dropna(subset=["date","close"])
                result = result[result["close"] > 0].sort_values("date").reset_index(drop=True)
                if len(result) >= 25:
                    return result
                errors.append("pykrx 과거 데이터 25거래일 미만")
            else:
                errors.append("pykrx 응답 필수 컬럼 누락")
        else:
            errors.append("pykrx 과거 데이터 응답 비어 있음")
    except Exception as exc:
        errors.append("pykrx " + type(exc).__name__ + ": " + str(exc)[:140])

    try:
        fallback = _fdr_history(code, start_date, end_date)
        if fallback is not None and not fallback.empty:
            fallback = fallback.copy()
            for col in ("close", "volume", "trading_value"):
                if col in fallback.columns:
                    fallback[col] = pd.to_numeric(fallback[col], errors="coerce")
            fallback = fallback.dropna(subset=["date","close"])
            fallback = fallback[fallback["close"] > 0].sort_values("date").reset_index(drop=True)
            if len(fallback) >= 25:
                return fallback[["date","close","volume","trading_value"]]
            errors.append("FinanceDataReader 과거 데이터 25거래일 미만")
        else:
            errors.append("FinanceDataReader 과거 데이터 응답 비어 있음")
    except Exception as exc:
        errors.append("FinanceDataReader " + type(exc).__name__ + ": " + str(exc)[:140])

    # Keep the UI diagnostic safe: no credentials are included in provider errors.
    return pd.DataFrame(columns=["date","close","volume","trading_value"])

@st.cache_data(ttl=10, show_spinner=False)
def get_live_quotes(tickers):
    """Fetch KIS domestic quote snapshots; retry transient server failures safely."""
    import time

    settings = get_settings()
    if not settings["kis_ready"]:
        raise RuntimeError("KIS_APP_KEY 또는 KIS_APP_SECRET이 Streamlit Secrets에서 확인되지 않습니다.")

    # A single string must be treated as one ticker, not iterated character by character.
    if isinstance(tickers, (str, int, np.integer)):
        ticker_values = [tickers]
    else:
        ticker_values = list(tickers or [])

    normalized = []
    for value in ticker_values:
        raw = str(value).strip()
        if not raw or raw.lower() == "nan":
            continue
        # Preserve six-character KRX codes (including letter suffixes); only pad
        # shorter numeric codes. Never slice a ticker to construct the request.
        code = raw.upper()
        if code.isdigit():
            code = code.zfill(6)
        if len(code) != 6 or not code.isalnum():
            continue
        if code not in normalized:
            normalized.append(code)

    if not normalized:
        raise RuntimeError("KIS 시세 조회 대상 종목코드가 없습니다. 종목코드가 6자리인지 확인해 주세요.")

    token = _get_token(settings)
    rows = []
    errors = []
    url = settings["kis_base_url"].rstrip("/") + "/uapi/domestic-stock/v1/quotations/inquire-price"

    for code in normalized:
        headers = {
            "Content-Type": "application/json; charset=utf-8",
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0 (compatible; PICKSTOCKAI/1.0)",
            "authorization": f"Bearer {token}",
            "appkey": settings["kis_app_key"],
            "appsecret": settings["kis_app_secret"],
            "tr_id": "FHKST01010100",
            "tr_cont": "",
            "custtype": "P",
        }
        params = {"fid_cond_mrkt_div_code": "J", "fid_input_iscd": code}
        try:
            body = {}
            last_error = ""
            for attempt in range(3):
                response = requests.get(url, headers=headers, params=params, timeout=15)
                if response.status_code == 401 and attempt < 2:
                    _token_cached.clear()
                    token = _get_token(settings)
                    headers["authorization"] = f"Bearer {token}"
                    time.sleep(0.3 * (attempt + 1))
                    continue
                if response.status_code >= 500:
                    detail = (response.text or "").strip()[:180]
                    last_error = f"HTTP {response.status_code}" + (f": {detail}" if detail else "")
                    if attempt < 2:
                        time.sleep(0.5 * (2 ** attempt))
                        continue
                    raise RuntimeError(last_error)
                response.raise_for_status()
                try:
                    body = response.json()
                except ValueError:
                    raise RuntimeError("KIS 응답이 JSON 형식이 아닙니다.")
                if body.get("rt_cd") == "0":
                    break
                msg_cd = str(body.get("msg_cd", ""))
                if msg_cd == "EGW00123" and attempt < 2:
                    _token_cached.clear()
                    token = _get_token(settings)
                    headers["authorization"] = f"Bearer {token}"
                    time.sleep(0.3 * (attempt + 1))
                    continue
                last_error = f"{msg_cd} {body.get('msg1', 'KIS API 오류')}".strip()
                break

            if body.get("rt_cd") != "0":
                errors.append(f"{code}: {last_error or body.get('msg1', 'KIS API 오류')}")
                time.sleep(0.2)
                continue

            out = body.get("output") or {}
            price = float(out.get("stck_prpr") or 0)
            if price <= 0:
                errors.append(f"{code}: 현재가 필드가 비어 있습니다.")
                time.sleep(0.2)
                continue
            rows.append({
                "ticker": code, "live_price": price,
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
            time.sleep(0.2)
        except Exception as exc:
            errors.append(f"{code}: {type(exc).__name__}: {str(exc)[:220]}")
            time.sleep(0.2)

    result = pd.DataFrame(rows)
    if result.empty and errors:
        raise RuntimeError("KIS 시세 조회 실패(재시도 후): " + " | ".join(errors[:4]))
    if errors and not result.empty:
        result.attrs["errors"] = errors
    return result

def _get_token(settings):
    return _token_cached(settings["kis_base_url"],settings["kis_app_key"],settings["kis_app_secret"])


@st.cache_data(ttl=72000, show_spinner=False)
def _token_cached(base, appkey, appsecret):
    """Issue and cache a KIS REST access token with actionable, secret-safe errors."""
    import json

    endpoint = base.rstrip("/") + "/oauth2/tokenP"
    payload = {
        "grant_type": "client_credentials",
        "appkey": str(appkey).strip(),
        "appsecret": str(appsecret).strip(),
    }
    headers = {
        "Content-Type": "application/json; charset=UTF-8",
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (compatible; PICKSTOCKAI/1.0)",
    }

    if not payload["appkey"] or not payload["appsecret"]:
        raise RuntimeError("KIS 앱키 또는 앱시크릿이 비어 있습니다. Streamlit Cloud Secrets를 확인해 주세요.")
    if len(payload["appkey"]) > 36 or len(payload["appsecret"]) > 180:
        raise RuntimeError("KIS 앱키/앱시크릿 길이가 공식 규격과 다릅니다. 앞뒤 공백이나 잘못 복사된 값을 확인해 주세요.")

    try:
        response = requests.post(
            endpoint,
            data=json.dumps(payload, ensure_ascii=False),
            headers=headers,
            timeout=20,
        )
    except requests.RequestException as exc:
        raise RuntimeError(
            f"KIS 토큰 서버 연결 실패({type(exc).__name__}). Streamlit Cloud의 외부 HTTPS 연결 상태를 확인해 주세요."
        ) from exc

    if response.status_code != 200:
        # The response body is useful for diagnosing KIS/WAF errors. Never log credentials.
        detail = (response.text or "").strip().replace(payload["appkey"], "[APPKEY]")
        detail = detail.replace(payload["appsecret"], "[APPSECRET]")[:500]
        env_name = "모의투자" if "openapivts" in base.lower() else "실전투자"
        if response.status_code == 403:
            hint = (
                f"{env_name} 도메인에서 403이 반환됐습니다. "
                "해당 환경에 맞는 앱키인지, KIS Developers에서 Open API 서비스 신청/사용 상태인지, "
                "앱키가 차단·폐기되지 않았는지 확인해 주세요. "
                "동일한 설정으로 로컬에서는 되고 Streamlit Cloud에서만 실패하면 서버 IP/보안정책 차단 여부를 "
                "한국투자증권 Open API 고객센터에 확인해야 합니다."
            )
        elif response.status_code == 429:
            hint = "토큰 발급 요청 제한(429)입니다. 토큰은 반복 발급하지 말고 잠시 기다린 뒤 다시 시도해 주세요."
        else:
            hint = f"KIS 토큰 발급 HTTP 오류({response.status_code})입니다. 앱키와 KIS_ENV 설정을 확인해 주세요."
        raise RuntimeError(f"{hint} 응답: {detail or '응답 본문 없음'}")

    try:
        body = response.json()
    except ValueError as exc:
        raise RuntimeError("KIS 토큰 서버가 JSON이 아닌 응답을 반환했습니다. KIS 도메인 또는 네트워크 차단 여부를 확인해 주세요.") from exc

    token = body.get("access_token")
    if not token:
        msg = str(body.get("msg1") or body.get("error_description") or body.get("error") or "access_token 필드 없음")
        raise RuntimeError(f"KIS 토큰 발급 응답에 access_token이 없습니다: {msg[:300]}")
    return token


def _demo_snapshot():
    names=["삼성전자","SK하이닉스","현대차","LG에너지솔루션","삼성바이오로직스","한미반도체","에코프로비엠","리가켐바이오","알테오젠","HLB","셀트리온","기아","NAVER","카카오","두산에너빌리티","레인보우로보틱스","HD현대일렉트릭","삼성중공업","에스엠","JYP Ent."]
    codes=["005930","000660","005380","373220","207940","042700","247540","141080","196170","028300","068270","000270","035420","035720","034020","277810","267260","010140","041510","035900"]
    rng=np.random.default_rng(42); rows=[]
    for i,(name,code) in enumerate(zip(names,codes)):
        rows.append({"ticker":code,"name":name,"market":"KOSPI" if i<6 or i in [11,12,13,14,17] else "KOSDAQ",
          "close":int(rng.integers(15000,250000)),"change_pct":round(float(rng.uniform(-2.5,5.5)),2),
          "volume":int(rng.integers(100000,5000000)),"trading_value":int(rng.integers(3000000000,150000000000))})
    return pd.DataFrame(rows).sort_values("trading_value",ascending=False).reset_index(drop=True)
