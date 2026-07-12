"""
core/auth.py

Login and per-workspace (tenant) isolation for the Streamlit app.

Design:
  - config/users.yaml stores credentials (bcrypt-hashed passwords via
    streamlit-authenticator's Hasher) and each user's tenant_id.
  - Signing up creates a new tenant_id (a slug of the workspace/company
    name) so a user's live-ingested data (see core/ingestion.py) is
    scoped to them and nobody else -- that's the actual multi-tenancy,
    not just a login screen in front of shared data.
  - This is real, working auth appropriate for a small number of
    workspaces on a single deployment. It is NOT a substitute for a
    proper identity provider (OAuth/SSO, password reset email delivery,
    audit logging) if this ever needs to handle many paying customers --
    that's a genuine scope boundary, documented rather than hidden.
"""

from __future__ import annotations

import os
import re
import secrets
from pathlib import Path

import yaml
import streamlit_authenticator as stauth

CONFIG_PATH = Path("config/users.yaml")


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "workspace"


def _default_config() -> dict:
    return {
        "credentials": {"usernames": {}},
        "cookie": {
            "name": "rada_auth",
            "key": os.environ.get("RADA_COOKIE_SECRET", secrets.token_hex(16)),
            "expiry_days": 7,
        },
    }


def load_config() -> dict:
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not CONFIG_PATH.exists():
        config = _default_config()
        save_config(config)
        return config
    with open(CONFIG_PATH) as f:
        return yaml.safe_load(f) or _default_config()


def save_config(config: dict) -> None:
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_PATH, "w") as f:
        yaml.safe_dump(config, f)


def get_authenticator(config: dict) -> "stauth.Authenticate":
    return stauth.Authenticate(
        config["credentials"],
        config["cookie"]["name"],
        config["cookie"]["key"],
        config["cookie"]["expiry_days"],
        auto_hash=False,  # passwords are pre-hashed at signup time
    )


def username_exists(config: dict, username: str) -> bool:
    return username in config["credentials"]["usernames"]


def unique_tenant_id(config: dict, workspace_name: str) -> str:
    base = _slugify(workspace_name)
    existing = {u.get("tenant_id") for u in config["credentials"]["usernames"].values()}
    slug = base
    n = 2
    while slug in existing:
        slug = f"{base}-{n}"
        n += 1
    return slug


def sign_up_user(config: dict, username: str, name: str, email: str, password: str, workspace_name: str) -> str:
    """Registers a new user with their own tenant_id. Returns the tenant_id.
    Raises ValueError if the username is taken or inputs are invalid."""
    username = username.strip().lower()
    if not username or not password or not workspace_name.strip():
        raise ValueError("Username, password, and workspace name are required.")
    if username_exists(config, username):
        raise ValueError("That username is already taken.")

    tenant_id = unique_tenant_id(config, workspace_name)
    hashed = stauth.Hasher().hash(password)

    config["credentials"]["usernames"][username] = {
        "name": name or username,
        "email": email,
        "password": hashed,
        "tenant_id": tenant_id,
        "workspace_name": workspace_name,
    }
    save_config(config)
    return tenant_id


def get_tenant_id(config: dict, username: str) -> str | None:
    user = config["credentials"]["usernames"].get(username)
    return user.get("tenant_id") if user else None
