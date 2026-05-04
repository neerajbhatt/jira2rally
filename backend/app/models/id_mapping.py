from datetime import datetime

from sqlmodel import Field, SQLModel


class IDMapping(SQLModel, table=True):
    __tablename__ = "id_mappings"

    id: int | None = Field(default=None, primary_key=True)
    migration_id: int = Field(foreign_key="migrations.id", index=True)
    jira_key: str = Field(index=True)
    rally_oid: str
    entity_type: str  # Iteration|Feature|UserStory|Defect|Task
    jira_project_key: str
    rally_project_name: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
