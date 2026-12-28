"""Supabase authentication and project persistence helpers."""
import streamlit as st
from supabase import create_client


@st.cache_resource
def _base_client(url: str, key: str):
    return create_client(url, key)


def configured():
    return bool(st.secrets.get("SUPABASE_URL") and st.secrets.get("SUPABASE_KEY"))


def client():
    if not configured():
        return None
    return _base_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])


def current_user():
    return st.session_state.get("user")


def sign_in(email, password):
    response = client().auth.sign_in_with_password({"email": email, "password": password})
    st.session_state["auth_access_token"] = response.session.access_token
    st.session_state["auth_refresh_token"] = response.session.refresh_token
    st.session_state["user"] = response.user
    st.session_state["db_client"] = None


def sign_up(email, password):
    response = client().auth.sign_up({"email": email, "password": password})
    if response.session:
        st.session_state["auth_access_token"] = response.session.access_token
        st.session_state["auth_refresh_token"] = response.session.refresh_token
        st.session_state["user"] = response.user
        st.session_state["db_client"] = None
    return response


def sign_out():
    try:
        db_client().auth.sign_out()
    finally:
        for key in ("auth_access_token", "auth_refresh_token", "user", "db_client"):
            st.session_state.pop(key, None)


def db_client():
    if st.session_state.get("db_client") is not None:
        return st.session_state["db_client"]
    base = client()
    if base is None:
        raise RuntimeError("Supabase is not configured.")
    access = st.session_state.get("auth_access_token")
    refresh = st.session_state.get("auth_refresh_token")
    if not access or not refresh:
        raise RuntimeError("Please sign in again.")
    base.auth.set_session(access, refresh)
    st.session_state["db_client"] = base
    return base
