from __future__ import annotations

from .database import Base, SessionLocal, engine, get_db

__all__ = [
    "Base",
    "engine",
    "SessionLocal",
    "get_db",
    "create_access_token",
    "verify_password",
    "get_password_hash",
    "get_current_user",
    "require_role",
]

_AUTH_EXPORTS = set(__all__[4:])


def __getattr__(name: str):
    """Load authentication helpers lazily to avoid the models/utils cycle."""
    if name in _AUTH_EXPORTS:
        from . import auth

        return getattr(auth, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
