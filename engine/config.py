import os
import streamlit as st

def _secret(name, default=""):
    try:
        return st.secrets.get(name, os.getenv(name, default))
    except Exception:
        return os.getenv(name, default)

def get_settings():
    key = _secret("KIS_APP_KEY")
    secret = _secret("KIS_APP_SECRET")
    base = _secret("KIS_BASE_URL", "https://openapi.koreainvestment.com:9443").rstrip("/")
    return {"kis_app_key": key, "kis_app_secret": secret, "kis_base_url": base,
            "kis_ready": bool(key and secret)}
