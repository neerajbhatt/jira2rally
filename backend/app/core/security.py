import time
import uuid
from collections import defaultdict
from threading import Lock

from cryptography.fernet import Fernet

from app.core.config import settings

_fernet: Fernet | None = None

# In-memory session store: {session_id: {tokens, last_active}}
_sessions: dict[str, dict] = {}
_session_lock = Lock()
SESSION_TIMEOUT = 30 * 60  # 30 minutes

# Rate limiting: {ip: [(timestamp, ...)]}
_rate_limits: dict[str, list[float]] = defaultdict(list)
_rate_lock = Lock()
RATE_LIMIT_WINDOW = 5 * 60  # 5 minutes
RATE_LIMIT_MAX = 5


def get_fernet() -> Fernet:
    global _fernet
    if _fernet is None:
        if not settings.fernet_key:
            raise ValueError(
                "FERNET_KEY not set. Generate with: "
                'python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"'
            )
        _fernet = Fernet(settings.fernet_key.encode())
    return _fernet


def encrypt_token(token: str) -> str:
    return get_fernet().encrypt(token.encode()).decode()


def decrypt_token(encrypted: str) -> str:
    return get_fernet().decrypt(encrypted.encode()).decode()


# --- Session Management ---


def create_session(jira_token: str, rally_token: str, jira_email: str) -> str:
    session_id = str(uuid.uuid4())
    with _session_lock:
        _sessions[session_id] = {
            "jira_token": encrypt_token(jira_token),
            "rally_token": encrypt_token(rally_token),
            "jira_email": encrypt_token(jira_email),
            "last_active": time.time(),
        }
    return session_id


def get_session(session_id: str) -> dict | None:
    with _session_lock:
        session = _sessions.get(session_id)
        if session is None:
            return None
        if time.time() - session["last_active"] > SESSION_TIMEOUT:
            del _sessions[session_id]
            return None
        session["last_active"] = time.time()
        return {
            "jira_token": decrypt_token(session["jira_token"]),
            "rally_token": decrypt_token(session["rally_token"]),
            "jira_email": decrypt_token(session["jira_email"]),
        }


def destroy_session(session_id: str) -> bool:
    with _session_lock:
        if session_id in _sessions:
            del _sessions[session_id]
            return True
        return False


def cleanup_expired_sessions() -> None:
    now = time.time()
    with _session_lock:
        expired = [
            sid for sid, s in _sessions.items()
            if now - s["last_active"] > SESSION_TIMEOUT
        ]
        for sid in expired:
            del _sessions[sid]


# --- Rate Limiting ---


def check_rate_limit(ip: str) -> bool:
    """Returns True if the request is allowed, False if rate-limited."""
    now = time.time()
    with _rate_lock:
        _rate_limits[ip] = [
            t for t in _rate_limits[ip] if now - t < RATE_LIMIT_WINDOW
        ]
        if len(_rate_limits[ip]) >= RATE_LIMIT_MAX:
            return False
        _rate_limits[ip].append(now)
        return True


def record_failed_attempt(ip: str) -> None:
    """Record a failed auth attempt for rate limiting. Already recorded in check_rate_limit."""
    pass
