"""Login for the private dashboard (Phase 3).

Security notes (there is no rule ID for the login UI; this is described in words):

* Environment variable **names** come from the single config file via
  ``config.require("secret_env_names")``. The two names used here are
  ``DASHBOARD_ADMIN_USER`` and ``DASHBOARD_ADMIN_PASSWORD_HASH`` (docs/07,
  names only). No new name is created and no value is ever printed, logged,
  committed or written to a file.
* docs/07 does not specify a password-hash format, so the stored value is
  deployment-owned. This module assumes deployment stores the lowercase
  hexadecimal SHA-256 digest of the owner's password. We hash the supplied
  password with SHA-256 and compare the two digests with
  ``hmac.compare_digest`` (constant time). If deployment chooses a different
  format, deployment must store a matching digest; no format or fallback is
  invented in this repository.
* Session tokens are kept in memory only. Missing credentials fail closed.
"""

from __future__ import annotations

import hashlib
import hmac
import os
import secrets

from ..config import Config

USER_ENV = "DASHBOARD_ADMIN_USER"
PASSWORD_HASH_ENV = "DASHBOARD_ADMIN_PASSWORD_HASH"


class Authenticator:
    """Check the owner's login against environment variables and hold tokens."""

    def __init__(self, config: Config) -> None:
        names = {str(name) for name in config.require("secret_env_names")}
        if not {USER_ENV, PASSWORD_HASH_ENV} <= names:
            raise RuntimeError(
                "dashboard secret names are missing from the single config file"
            )
        self._user_name = USER_ENV
        self._hash_name = PASSWORD_HASH_ENV
        self._tokens: set[str] = set()

    def login(self, username: str, password: str) -> str | None:
        """Return a fresh token on success, otherwise ``None``.

        The environment values are read at call time, read-only, and never
        echoed. Both comparisons are constant time.
        """
        expected_user = os.environ.get(self._user_name)
        expected_hash = os.environ.get(self._hash_name)
        if not expected_user or not expected_hash:
            return None

        user_ok = hmac.compare_digest(
            str(username).encode("utf-8"), str(expected_user).encode("utf-8")
        )
        supplied = hashlib.sha256(str(password).encode("utf-8")).hexdigest()
        hash_ok = hmac.compare_digest(supplied.encode("ascii"), str(expected_hash).encode("utf-8"))
        if not (user_ok and hash_ok):
            return None

        token = secrets.token_urlsafe(32)
        self._tokens.add(token)
        return token

    def is_valid(self, token: str | None) -> bool:
        """True only for a token issued by this instance in this process."""
        return bool(token) and token in self._tokens
