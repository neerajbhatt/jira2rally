from datetime import datetime

from sqlmodel import Field, SQLModel


class Migration(SQLModel, table=True):
    __tablename__ = "migrations"

    id: int | None = Field(default=None, primary_key=True)
    status: str = Field(default="pending")  # pending|in_progress|completed|failed
    jira_project_key: str
    rally_project_name: str
    encrypted_jira_token: str | None = None
    encrypted_rally_token: str | None = None
    encrypted_jira_email: str | None = None
    total_items: int | None = None
    current_entity_type: str | None = None
    current_item_key: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: datetime | None = None
    completed_at: datetime | None = None
