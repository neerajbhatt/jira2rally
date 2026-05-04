from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel

from app.core.security import check_rate_limit, create_session, destroy_session
from app.services import jira_client, rally_client

router = APIRouter(prefix="/api/auth", tags=["auth"])


class ValidateRequest(BaseModel):
    jira_email: str
    jira_token: str
    rally_api_key: str


class ValidateResponse(BaseModel):
    jira: dict
    rally: dict
    session_created: bool


@router.post("/validate", response_model=ValidateResponse)
def validate_tokens(body: ValidateRequest, request: Request, response: Response):
    client_ip = request.client.host if request.client else "unknown"

    if not check_rate_limit(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Too many authentication attempts. Try again later.",
        )

    jira_result = jira_client.validate_token(body.jira_email, body.jira_token)
    rally_result = rally_client.validate_token(body.rally_api_key)

    session_created = False
    if jira_result.get("valid") and rally_result.get("valid"):
        session_id = create_session(body.jira_token, body.rally_api_key, body.jira_email)
        response.set_cookie(
            key="session_id",
            value=session_id,
            httponly=True,
            samesite="lax",
            secure=False,  # Set True in production with HTTPS
            max_age=30 * 60,
        )
        session_created = True

    return ValidateResponse(
        jira=jira_result,
        rally=rally_result,
        session_created=session_created,
    )


@router.delete("/session")
def logout(request: Request, response: Response):
    session_id = request.cookies.get("session_id")
    if session_id:
        destroy_session(session_id)
    response.delete_cookie("session_id")
    return {"detail": "Logged out"}
