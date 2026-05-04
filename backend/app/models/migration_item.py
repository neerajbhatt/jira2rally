from datetime import datetime

from sqlmodel import Field, SQLModel


class MigrationItem(SQLModel, table=True):
    __tablename__ = "migration_items"

    id: int | None = Field(default=None, primary_key=True)
    migration_id: int = Field(foreign_key="migrations.id", index=True)
    jira_key: str = Field(index=True)
    rally_oid: str | None = None
    entity_type: str  # Iteration|Feature|UserStory|Defect|Task
    status: str = Field(default="pending")  # pending|success|failed|skipped
    error_message: str | None = None
    skip_reason: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime | None = None
