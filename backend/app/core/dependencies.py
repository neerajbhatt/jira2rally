from fastapi import Cookie, HTTPException, Request

from app.core import security


def get_current_session(
    request: Request,
    session_id: str | None = Cookie(default=None),
) -> dict:
    """Dependency: extracts and validates the session from HTTP-only cookie."""
    if not session_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
    session = security.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=401, detail="Session expired or invalid")
    return session
