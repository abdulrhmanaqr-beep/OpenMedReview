"""Supabase authentication and project persistence helpers."""
import streamlit as st
from supabase import create_client


def configured():
    try:
        return bool(st.secrets["SUPABASE_URL"] and st.secrets["SUPABASE_KEY"])
    except Exception:
        return False


def client():
    if not configured():
        raise RuntimeError("Supabase is not configured. Add SUPABASE_URL and SUPABASE_KEY in Streamlit Secrets.")
    # Create a per-session client; never share one mutable authenticated client across users.
    api = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])
    access = st.session_state.get("auth_access_token")
    refresh = st.session_state.get("auth_refresh_token")
    if access and refresh:
        session = api.auth.set_session(access, refresh)
        if session and session.session:
            st.session_state["auth_access_token"] = session.session.access_token
            st.session_state["auth_refresh_token"] = session.session.refresh_token
    return api


def sign_in(email, password):
    api = client()
    response = api.auth.sign_in_with_password({"email": email, "password": password})
    st.session_state["auth_access_token"] = response.session.access_token
    st.session_state["auth_refresh_token"] = response.session.refresh_token
    st.session_state["user_id"] = response.user.id
    st.session_state["user_email"] = response.user.email


def sign_up(email, password):
    api = client()
    response = api.auth.sign_up({"email": email, "password": password})
    if response.session:
        st.session_state["auth_access_token"] = response.session.access_token
        st.session_state["auth_refresh_token"] = response.session.refresh_token
        st.session_state["user_id"] = response.user.id
        st.session_state["user_email"] = response.user.email
    return response


def sign_out():
    for key in ("auth_access_token", "auth_refresh_token", "user_id", "user_email", "active_project_id"):
        st.session_state.pop(key, None)


def db():
    if not st.session_state.get("auth_access_token"):
        raise RuntimeError("Please sign in.")
    return client()
