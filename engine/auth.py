import os
import streamlit as st
from supabase import create_client

# Explicit server-side administrator allowlist. Never trust user-editable metadata for roles.
ADMIN_EMAILS = {"bluse323@gmail.com"}

def is_admin(user=None):
    user = user or current_user()
    if not user:
        return False
    return str(user.get("email", "")).strip().lower() in ADMIN_EMAILS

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
    """Authenticate and persist only a confirmed Supabase session in Streamlit state."""
    if client is None:
        raise RuntimeError("Supabase 연결이 없습니다. SUPABASE_URL과 SUPABASE_ANON_KEY를 확인해 주세요.")
    email = (email or "").strip()
    if not email or not password:
        raise ValueError("이메일과 비밀번호를 모두 입력해 주세요.")

    result = client.auth.sign_in_with_password({"email": email, "password": password})
    if not result.user or not result.session:
        st.session_state.pop("auth_user", None)
        raise RuntimeError("Supabase 로그인 응답에 유효한 세션이 없습니다. 이메일 인증 상태와 Supabase Auth 설정을 확인해 주세요.")

    st.session_state["auth_user"] = {
        "id": result.user.id,
        "email": result.user.email,
        "display_name": (result.user.user_metadata or {}).get("display_name", email.split("@")[0])
    }
    return True

def sign_out(client):
    try:
        client.auth.sign_out()
    finally:
        st.session_state.pop("auth_user", None)

def send_password_reset(client, email):
    client.auth.reset_password_email(email)


def get_supabase_admin_client():
    """Create a privileged client only on the Streamlit server, never in browser code."""
    url = _setting("SUPABASE_URL")
    service_key = _setting("SUPABASE_SERVICE_ROLE_KEY")
    if not url or not service_key:
        return None
    if "supabase_admin_client" not in st.session_state:
        st.session_state["supabase_admin_client"] = create_client(url, service_key)
    return st.session_state["supabase_admin_client"]


def list_members(admin_client):
    """Return Supabase Auth users for the protected administrator screen."""
    response = admin_client.auth.admin.list_users()
    users = response if isinstance(response, list) else getattr(response, "users", [])
    return sorted(users, key=lambda item: (getattr(item, "created_at", "") or ""), reverse=True)


def update_member_profile(admin_client, user_id, display_name):
    response = admin_client.auth.admin.update_user_by_id(
        user_id, {"user_metadata": {"display_name": display_name}}
    )
    return response.user


def delete_member(admin_client, user_id):
    """Permanently delete a Supabase Auth user. Caller must enforce admin safeguards."""
    return admin_client.auth.admin.delete_user(user_id)


def set_member_ban(admin_client, user_id, banned):
    duration = "876000h" if banned else "none"
    response = admin_client.auth.admin.update_user_by_id(
        user_id, {"ban_duration": duration}
    )
    return response.user


# Explicit public authentication/admin API for app.py imports.
__all__ = [
    "get_supabase_client", "current_user", "sign_up", "sign_in",
    "sign_out", "send_password_reset", "is_admin",
    "get_supabase_admin_client", "list_members",
    "update_member_profile", "set_member_ban", "delete_member",
]
