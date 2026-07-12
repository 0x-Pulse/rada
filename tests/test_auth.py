import os

import pytest

from core import auth


@pytest.fixture(autouse=True)
def _isolate_config(tmp_path, monkeypatch):
    """Point CONFIG_PATH at a throwaway file per test so tests never
    touch (or depend on) a real config/users.yaml."""
    monkeypatch.setattr(auth, "CONFIG_PATH", tmp_path / "users.yaml")
    yield


def test_signup_creates_tenant_and_hashes_password():
    config = auth.load_config()
    tenant_id = auth.sign_up_user(config, "alice", "Alice", "a@x.com", "secret123", "Alice Courier Co")
    assert tenant_id == "alice-courier-co"

    stored = config["credentials"]["usernames"]["alice"]
    assert stored["password"] != "secret123"  # never store plaintext
    assert stored["password"].startswith("$2")  # bcrypt marker


def test_signup_rejects_duplicate_username():
    config = auth.load_config()
    auth.sign_up_user(config, "bob", "Bob", "b@x.com", "pw", "Bob Co")
    with pytest.raises(ValueError):
        auth.sign_up_user(config, "bob", "Bob2", "b2@x.com", "pw2", "Other Co")


def test_signup_rejects_empty_fields():
    config = auth.load_config()
    with pytest.raises(ValueError):
        auth.sign_up_user(config, "", "", "", "", "")


def test_two_workspaces_with_same_name_get_distinct_tenant_ids():
    config = auth.load_config()
    t1 = auth.sign_up_user(config, "u1", "U1", "u1@x.com", "pw", "Same Name Co")
    t2 = auth.sign_up_user(config, "u2", "U2", "u2@x.com", "pw", "Same Name Co")
    assert t1 != t2
    assert t1 == "same-name-co"
    assert t2 == "same-name-co-2"


def test_get_tenant_id_returns_none_for_unknown_user():
    config = auth.load_config()
    assert auth.get_tenant_id(config, "nobody") is None


def test_config_persists_across_loads(tmp_path):
    config = auth.load_config()
    auth.sign_up_user(config, "carol", "Carol", "c@x.com", "pw", "Carol Co")

    reloaded = auth.load_config()
    assert auth.username_exists(reloaded, "carol")
    assert auth.get_tenant_id(reloaded, "carol") == "carol-co"
