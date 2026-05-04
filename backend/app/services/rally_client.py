"""Rally WSAPI client wrapper using pyral."""

import structlog
from pyral import Rally

logger = structlog.get_logger()


def validate_token(api_key: str) -> dict:
    """Validate Rally API key. Returns workspace info on success."""
    try:
        rally = Rally(
            server="rally1.rallydev.com",
            apikey=api_key,
            timeout=30,
        )
        user = rally.getUserInfo()
        if user:
            return {
                "valid": True,
                "display_name": user[0].DisplayName if user else "Rally User",
            }
        return {"valid": False, "error": "Could not retrieve Rally user info"}
    except Exception as e:
        logger.warning("rally_validation_failed", error=str(e))
        return {"valid": False, "error": f"Rally authentication failed: {str(e)}"}


def get_rally_client(api_key: str, project_name: str | None = None) -> Rally:
    """Create an authenticated Rally client."""
    rally = Rally(
        server="rally1.rallydev.com",
        apikey=api_key,
        timeout=30,
    )
    if project_name:
        rally.setProject(project_name)
    return rally


def list_projects(api_key: str) -> list[dict]:
    """List all projects accessible to the API key."""
    try:
        rally = get_rally_client(api_key)
        response = rally.get("Project", fetch="Name,ObjectID,State", order="Name ASC", pagesize=200)
        projects = []
        for p in response:
            projects.append({
                "name": p.Name,
                "oid": str(p.ObjectID),
                "state": getattr(p, "State", "Open"),
            })
        return projects
    except Exception as e:
        logger.error("rally_list_projects_error", error=str(e))
        raise


def create_iteration(rally: Rally, name: str, start_date: str | None, end_date: str | None) -> str:
    """Create a Rally Iteration. Returns ObjectID."""
    item_data = {"Name": name}
    if start_date:
        item_data["StartDate"] = start_date
    if end_date:
        item_data["EndDate"] = end_date

    try:
        result = rally.put("Iteration", item_data)
        return str(result.ObjectID)
    except Exception as e:
        logger.error("rally_create_iteration_error", name=name, error=str(e))
        raise


def create_feature(rally: Rally, name: str, description: str = "") -> str:
    """Create a Rally PortfolioItem/Feature. Returns ObjectID."""
    item_data = {
        "Name": name,
        "Description": description,
    }
    try:
        result = rally.put("PortfolioItem/Feature", item_data)
        return str(result.ObjectID)
    except Exception as e:
        logger.error("rally_create_feature_error", name=name, error=str(e))
        raise


def create_user_story(
    rally: Rally,
    name: str,
    description: str = "",
    plan_estimate: float | None = None,
    schedule_state: str | None = None,
    priority: str | None = None,
    owner_email: str | None = None,
    tags: list[str] | None = None,
    feature_oid: str | None = None,
    iteration_oid: str | None = None,
) -> str:
    """Create a Rally HierarchicalRequirement (UserStory). Returns ObjectID."""
    item_data: dict = {
        "Name": name,
        "Description": description,
    }
    if plan_estimate is not None:
        item_data["PlanEstimate"] = plan_estimate
    if schedule_state:
        item_data["ScheduleState"] = schedule_state
    if priority:
        item_data["Priority"] = priority
    if feature_oid:
        item_data["PortfolioItem"] = f"/portfolioitem/feature/{feature_oid}"
    if iteration_oid:
        item_data["Iteration"] = f"/iteration/{iteration_oid}"
    if owner_email:
        try:
            users = rally.get("User", query=f'EmailAddress = "{owner_email}"', fetch="ObjectID")
            for user in users:
                item_data["Owner"] = f"/user/{user.ObjectID}"
                break
        except Exception:
            pass
    if tags:
        tag_refs = []
        for tag_name in tags:
            try:
                existing = rally.get("Tag", query=f'Name = "{tag_name}"', fetch="ObjectID")
                found = False
                for t in existing:
                    tag_refs.append({"_ref": f"/tag/{t.ObjectID}"})
                    found = True
                    break
                if not found:
                    new_tag = rally.put("Tag", {"Name": tag_name})
                    tag_refs.append({"_ref": f"/tag/{new_tag.ObjectID}"})
            except Exception:
                pass
        if tag_refs:
            item_data["Tags"] = tag_refs

    try:
        result = rally.put("HierarchicalRequirement", item_data)
        return str(result.ObjectID)
    except Exception as e:
        logger.error("rally_create_user_story_error", name=name, error=str(e))
        raise


def create_defect(
    rally: Rally,
    name: str,
    description: str = "",
    priority: str | None = None,
    schedule_state: str | None = None,
    owner_email: str | None = None,
    iteration_oid: str | None = None,
) -> str:
    """Create a Rally Defect. Returns ObjectID."""
    item_data: dict = {
        "Name": name,
        "Description": description,
    }
    if priority:
        item_data["Priority"] = priority
    if schedule_state:
        item_data["ScheduleState"] = schedule_state
    if iteration_oid:
        item_data["Iteration"] = f"/iteration/{iteration_oid}"
    if owner_email:
        try:
            users = rally.get("User", query=f'EmailAddress = "{owner_email}"', fetch="ObjectID")
            for user in users:
                item_data["Owner"] = f"/user/{user.ObjectID}"
                break
        except Exception:
            pass

    try:
        result = rally.put("Defect", item_data)
        return str(result.ObjectID)
    except Exception as e:
        logger.error("rally_create_defect_error", name=name, error=str(e))
        raise


def create_task(
    rally: Rally,
    name: str,
    description: str = "",
    work_product_oid: str | None = None,
    owner_email: str | None = None,
) -> str:
    """Create a Rally Task. Returns ObjectID."""
    item_data: dict = {
        "Name": name,
        "Description": description,
    }
    if work_product_oid:
        item_data["WorkProduct"] = f"/hierarchicalrequirement/{work_product_oid}"
    if owner_email:
        try:
            users = rally.get("User", query=f'EmailAddress = "{owner_email}"', fetch="ObjectID")
            for user in users:
                item_data["Owner"] = f"/user/{user.ObjectID}"
                break
        except Exception:
            pass

    try:
        result = rally.put("Task", item_data)
        return str(result.ObjectID)
    except Exception as e:
        logger.error("rally_create_task_error", name=name, error=str(e))
        raise
