import os
import streamlit as st

def _secret(name, default=""):
    try:
        return st.secrets.get(name, os.getenv(name, default))
    except Exception:
        return os.getenv(name, default)

def get_settings():
    key = str(_secret("KIS_APP_KEY") or "").strip()
    secret = str(_secret("KIS_APP_SECRET") or "").strip()
    krx_id = _secret("KRX_ID")
    krx_pw = _secret("KRX_PW")
    env = str(_secret("KIS_ENV", "real")).strip().lower()
    default_base = (
        "https://openapivts.koreainvestment.com:29443"
        if env in {"demo", "paper", "virtual", "모의"}
        else "https://openapi.koreainvestment.com:9443"
    )
    base = str(_secret("KIS_BASE_URL", default_base) or default_base).strip().rstrip("/")
    return {"kis_app_key": key, "kis_app_secret": secret, "kis_base_url": base,
            "kis_env": env, "kis_ready": bool(key and secret),
            "krx_ready": bool(krx_id and krx_pw)}
