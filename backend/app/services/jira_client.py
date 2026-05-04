"""Jira REST API client wrapper for extraction."""

import structlog
from jira import JIRA, JIRAError

logger = structlog.get_logger()


def validate_token(email: str, token: str) -> dict:
    """Validate Jira credentials. Returns user info on success."""
    try:
        client = JIRA(
            server="https://jira.atlassian.com",
            basic_auth=(email, token),
            max_retries=0,
            timeout=30,
        )
        # The server URL will be overridden per-org; for validation we just
        # need to confirm the token works. We'll use the myself() endpoint.
        user = client.myself()
        return {
            "valid": True,
            "display_name": user.get("displayName", email),
            "email": user.get("emailAddress", email),
        }
    except JIRAError as e:
        logger.warning("jira_validation_failed", status=e.status_code, text=str(e.text))
        return {"valid": False, "error": f"Jira authentication failed: {e.status_code}"}
    except Exception as e:
        logger.error("jira_validation_error", error=str(e))
        return {"valid": False, "error": f"Could not connect to Jira: {str(e)}"}


def get_jira_client(server: str, email: str, token: str) -> JIRA:
    """Create an authenticated Jira client."""
    return JIRA(
        server=server,
        basic_auth=(email, token),
        max_retries=1,
        timeout=30,
    )


def list_projects(email: str, token: str, server: str = "https://jira.atlassian.com") -> list[dict]:
    """List all projects accessible to the token."""
    try:
        client = get_jira_client(server, email, token)
        projects = client.projects()
        return [
            {
                "key": p.key,
                "name": p.name,
                "lead": getattr(p, "lead", {}).get("displayName", "") if isinstance(getattr(p, "lead", None), dict) else str(getattr(p.lead, "displayName", "")) if hasattr(p, "lead") and p.lead else "",
            }
            for p in projects
        ]
    except Exception as e:
        logger.error("jira_list_projects_error", error=str(e))
        raise


def scan_project(email: str, token: str, project_key: str, server: str = "https://jira.atlassian.com") -> dict:
    """Scan a Jira project and return item counts by entity type."""
    client = get_jira_client(server, email, token)
    counts = {}

    # Sprints via board
    try:
        boards = client.boards(projectKeyOrID=project_key)
        sprint_count = 0
        for board in boards:
            try:
                sprints = client.sprints(board.id)
                sprint_count += len(sprints)
            except Exception:
                pass
        counts["Sprint"] = sprint_count
    except Exception:
        counts["Sprint"] = 0

    # Issues by type
    type_map = {
        "Epic": "Epic",
        "Story": "Story",
        "Bug": "Bug",
        "Task": "Task",
        "Sub-task": "Sub-task",
    }

    for jira_type, label in type_map.items():
        jql = f'project = "{project_key}" AND issuetype = "{jira_type}"'
        try:
            result = client.search_issues(jql, maxResults=0)
            counts[label] = result.total
        except Exception:
            counts[label] = 0

    return counts


def extract_sprints(email: str, token: str, project_key: str, server: str = "https://jira.atlassian.com") -> list[dict]:
    """Extract all sprints for a project."""
    client = get_jira_client(server, email, token)
    sprints = []
    try:
        boards = client.boards(projectKeyOrID=project_key)
        for board in boards:
            try:
                board_sprints = client.sprints(board.id)
                for s in board_sprints:
                    sprints.append({
                        "id": s.id,
                        "name": s.name,
                        "state": s.state,
                        "start_date": getattr(s, "startDate", None),
                        "end_date": getattr(s, "endDate", None),
                    })
            except Exception:
                pass
    except Exception as e:
        logger.warning("extract_sprints_error", project=project_key, error=str(e))
    return sprints


def extract_issues(
    email: str,
    token: str,
    project_key: str,
    issue_type: str,
    server: str = "https://jira.atlassian.com",
) -> list[dict]:
    """Extract all issues of a given type from a Jira project."""
    client = get_jira_client(server, email, token)
    issues = []
    start = 0
    page_size = 50

    jql = f'project = "{project_key}" AND issuetype = "{issue_type}" ORDER BY created ASC'

    while True:
        try:
            page = client.search_issues(
                jql,
                startAt=start,
                maxResults=page_size,
                expand="renderedFields",
                fields="summary,description,status,priority,assignee,labels,customfield_10016,parent,sprint,issuetype",
            )
        except Exception as e:
            logger.error("extract_issues_error", project=project_key, type=issue_type, error=str(e))
            break

        for issue in page:
            fields = issue.fields
            rendered = issue.renderedFields if hasattr(issue, "renderedFields") else None

            issues.append({
                "key": issue.key,
                "summary": fields.summary,
                "description": rendered.description if rendered and hasattr(rendered, "description") else (fields.description or ""),
                "status": str(fields.status) if fields.status else None,
                "priority": str(fields.priority) if fields.priority else None,
                "assignee": fields.assignee.emailAddress if fields.assignee and hasattr(fields.assignee, "emailAddress") else None,
                "labels": fields.labels or [],
                "story_points": getattr(fields, "customfield_10016", None),
                "parent_key": fields.parent.key if hasattr(fields, "parent") and fields.parent else None,
                "sprint_id": fields.sprint.id if hasattr(fields, "sprint") and fields.sprint else None,
                "issue_type": str(fields.issuetype) if fields.issuetype else issue_type,
            })

        if start + page_size >= page.total:
            break
        start += page_size

    return issues
