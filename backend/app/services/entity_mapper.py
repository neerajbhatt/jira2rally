"""Maps Jira entities/fields to Rally equivalents."""

# Jira Status → Rally ScheduleState mapping
STATUS_MAP: dict[str, str] = {
    "To Do": "Defined",
    "Open": "Defined",
    "Backlog": "Defined",
    "In Progress": "In-Progress",
    "In Review": "In-Progress",
    "In Development": "In-Progress",
    "Done": "Completed",
    "Closed": "Completed",
    "Resolved": "Completed",
    "Accepted": "Accepted",
}

# Jira Priority → Rally Priority mapping
PRIORITY_MAP: dict[str, str] = {
    "Highest": "Resolve Immediately",
    "High": "High Attention",
    "Medium": "Normal",
    "Low": "Low",
    "Lowest": "Low",
}


def map_status(jira_status: str | None) -> str | None:
    if not jira_status:
        return None
    return STATUS_MAP.get(jira_status, "Defined")


def map_priority(jira_priority: str | None) -> str | None:
    if not jira_priority:
        return None
    return PRIORITY_MAP.get(jira_priority, "Normal")
