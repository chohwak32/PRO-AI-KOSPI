import os
import streamlit as st
from supabase import create_client

def _setting(name):
    try:
        value = st.secrets.get(name, "")
    except Exception:
        value = ""
    return value or os.getenv(name, "")

def get_supabase_client():
    url = _setting("SUPABASE_URL")
    key = _setting("SUPABASE_ANON_KEY")
    if not url or not key:
        return None
    if "supabase_client" not in st.session_state:
        st.session_state["supabase_client"] = create_client(url, key)
    return st.session_state["supabase_client"]

def current_user():
    return st.session_state.get("auth_user")

def sign_up(client, email, password, display_name):
    result = client.auth.sign_up({
        "email": email,
        "password": password,
        "options": {"data": {"display_name": display_name}}
    })
    if result.session and result.user:
        st.session_state["auth_user"] = {
            "id": result.user.id,
            "email": result.user.email,
            "display_name": (result.user.user_metadata or {}).get("display_name", display_name)
        }
        return True
    return False

def sign_in(client, email, password):
    result = client.auth.sign_in_with_password({"email": email, "password": password})
    if result.user:
        st.session_state["auth_user"] = {
            "id": result.user.id,
            "email": result.user.email,
            "display_name": (result.user.user_metadata or {}).get("display_name", email.split("@")[0])
        }
    return result.user is not None

def sign_out(client):
    try:
        client.auth.sign_out()
    finally:
        st.session_state.pop("auth_user", None)

def send_password_reset(client, email):
    client.auth.reset_password_email(email)
