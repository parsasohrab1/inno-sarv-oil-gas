import pytest
from fastapi import HTTPException

from cmai.api import LoginBody, TOKENS, _auth, login, logout


def test_login_token_is_revoked_by_server_logout(monkeypatch):
    monkeypatch.setenv("CMAI_PASSWORD_ENGINEER", "temporary-test-secret")
    result = login(LoginBody(username="engineer", password="temporary-test-secret"))
    token = result["token"]
    assert token in TOKENS
    assert _auth(f"Bearer {token}")["username"] == "engineer"

    logout(authorization=f"Bearer {token}", _user={"username": "engineer", "role": "مهندس فرایند"})
    assert token not in TOKENS
    with pytest.raises(HTTPException) as error:
        _auth(f"Bearer {token}")
    assert error.value.status_code == 401
