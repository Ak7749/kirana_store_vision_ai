"""Google OAuth helpers for the Streamlit app."""

from __future__ import annotations

import json
from typing import Dict
from urllib.request import Request, urlopen

import streamlit as st
from streamlit_oauth import OAuth2Component


_AUTH_KEY = "user"
_TOKEN_KEY = "google_oauth_token"
_LOGGED_IN_KEY = "logged_in"
_LOGIN_STARTED_KEY = "login_started"

GOOGLE_AUTHORIZE_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_REVOKE_URL = "https://oauth2.googleapis.com/revoke"
GOOGLE_USERINFO_URL = "https://openidconnect.googleapis.com/v1/userinfo"
GOOGLE_SCOPE = "openid email profile"


def _get_oauth_config() -> Dict[str, str]:
    """Return Google OAuth config from Streamlit secrets."""
    try:
        config = dict(st.secrets["google_oauth"])
    except Exception:
        config = {}

    return {
        "client_id": str(config.get("client_id", "")),
        "client_secret": str(config.get("client_secret", "")),
        "redirect_uri": str(config.get("redirect_uri", "")),
    }


def is_oauth_configured() -> bool:
    """Return True when Google OAuth secrets are configured."""
    config = _get_oauth_config()
    return all(config.values())


def _ensure_auth_state() -> None:
    """Initialize auth keys in session state if needed."""
    if _AUTH_KEY not in st.session_state:
        st.session_state[_AUTH_KEY] = None
    if _TOKEN_KEY not in st.session_state:
        st.session_state[_TOKEN_KEY] = None
    if _LOGGED_IN_KEY not in st.session_state:
        st.session_state[_LOGGED_IN_KEY] = False
    if _LOGIN_STARTED_KEY not in st.session_state:
        st.session_state[_LOGIN_STARTED_KEY] = False


def _fetch_google_user(token: dict) -> dict:
    """Fetch the Google user profile using the access token."""
    access_token = token.get("access_token", "")
    request = Request(
        GOOGLE_USERINFO_URL,
        headers={"Authorization": f"Bearer {access_token}"},
    )
    with urlopen(request, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def login() -> None:
    """Render a Google OAuth login screen and store the user in session state."""
    _ensure_auth_state()

    if is_authenticated():
        user = get_user_info()
        st.success(f"Logged in as {user['name']} ({user['email']})")
        return

    st.subheader("Login")
    st.caption("Sign in with Google to continue.")

    config = _get_oauth_config()

    if not is_oauth_configured():
        st.warning(
            "Google OAuth is not configured yet. Add `google_oauth.client_id`, "
            "`google_oauth.client_secret`, and `google_oauth.redirect_uri` in "
            "`.streamlit/secrets.toml`."
        )
        st.code(
            "[google_oauth]\n"
            'client_id = "YOUR_GOOGLE_CLIENT_ID"\n'
            'client_secret = "YOUR_GOOGLE_CLIENT_SECRET"\n'
            'redirect_uri = "http://localhost:8501/component/streamlit_oauth.authorize_button"',
            language="toml",
        )
        return

    if not st.session_state[_LOGIN_STARTED_KEY]:
        if st.button("Login with Google", use_container_width=True):
            st.session_state[_LOGIN_STARTED_KEY] = True
            st.rerun()
        return

    st.caption("Complete Google sign-in in the popup window.")

    oauth2 = OAuth2Component(
        config["client_id"],
        config["client_secret"],
        GOOGLE_AUTHORIZE_URL,
        GOOGLE_TOKEN_URL,
        GOOGLE_TOKEN_URL,
        GOOGLE_REVOKE_URL,
    )

    result = oauth2.authorize_button(
        "Continue with Google",
        config["redirect_uri"],
        GOOGLE_SCOPE,
        pkce="S256",
        use_container_width=True,
        key="google_oauth_button",
    )

    if result and "token" in result:
        token = result["token"]
        try:
            profile = _fetch_google_user(token)
        except Exception:
            st.error("Google login succeeded, but user profile could not be loaded.")
            return

        st.session_state[_TOKEN_KEY] = token
        st.session_state[_AUTH_KEY] = {
            "name": profile.get("name", "Google User"),
            "email": profile.get("email", ""),
            "provider": "google",
        }
        st.session_state[_LOGGED_IN_KEY] = True
        st.session_state[_LOGIN_STARTED_KEY] = False
        st.success("Login successful.")
        st.rerun()

    if st.button("Back", key="cancel_google_login"):
        st.session_state[_LOGIN_STARTED_KEY] = False
        st.rerun()


def logout() -> None:
    """Clear auth state and return to the login screen."""
    _ensure_auth_state()
    theme_mode = st.session_state.get("theme_mode", "System Default")
    st.session_state.clear()
    st.session_state["theme_mode"] = theme_mode
    st.session_state[_AUTH_KEY] = None
    st.session_state[_TOKEN_KEY] = None
    st.session_state[_LOGGED_IN_KEY] = False
    st.session_state[_LOGIN_STARTED_KEY] = False


def is_authenticated() -> bool:
    """Return True when a user is logged in."""
    _ensure_auth_state()
    user = st.session_state.get(_AUTH_KEY)
    return bool(st.session_state.get(_LOGGED_IN_KEY) and user and user.get("email"))


def get_user_info() -> Dict[str, str]:
    """Return the current user's name and email."""
    _ensure_auth_state()

    if not is_authenticated():
        return {"name": "", "email": ""}

    user = st.session_state[_AUTH_KEY]
    return {
        "name": str(user.get("name", "")),
        "email": str(user.get("email", "")),
    }
