from fastapi import APIRouter, Depends

from app.core.dependencies import get_current_session
from app.services import jira_client, rally_client

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.get("/jira")
def list_jira_projects(session: dict = Depends(get_current_session)):
    projects = jira_client.list_projects(
        email=session["jira_email"],
        token=session["jira_token"],
    )
    return {"projects": projects}


@router.get("/rally")
def list_rally_projects(session: dict = Depends(get_current_session)):
    projects = rally_client.list_projects(api_key=session["rally_token"])
    return {"projects": projects}
