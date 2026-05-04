"""Initial tables: migrations, migration_items, id_mappings

Revision ID: 001
Revises:
Create Date: 2026-05-04

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "migrations",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("status", sa.String(), nullable=False, server_default="pending"),
        sa.Column("jira_project_key", sa.String(), nullable=False),
        sa.Column("rally_project_name", sa.String(), nullable=False),
        sa.Column("encrypted_jira_token", sa.Text(), nullable=True),
        sa.Column("encrypted_rally_token", sa.Text(), nullable=True),
        sa.Column("encrypted_jira_email", sa.Text(), nullable=True),
        sa.Column("total_items", sa.Integer(), nullable=True),
        sa.Column("current_entity_type", sa.String(), nullable=True),
        sa.Column("current_item_key", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("started_at", sa.DateTime(), nullable=True),
        sa.Column("completed_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "migration_items",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("migration_id", sa.Integer(), nullable=False),
        sa.Column("jira_key", sa.String(), nullable=False),
        sa.Column("rally_oid", sa.String(), nullable=True),
        sa.Column("entity_type", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False, server_default="pending"),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("skip_reason", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["migration_id"], ["migrations.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_migration_items_migration_id", "migration_items", ["migration_id"])
    op.create_index("ix_migration_items_jira_key", "migration_items", ["jira_key"])

    op.create_table(
        "id_mappings",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("migration_id", sa.Integer(), nullable=False),
        sa.Column("jira_key", sa.String(), nullable=False),
        sa.Column("rally_oid", sa.String(), nullable=False),
        sa.Column("entity_type", sa.String(), nullable=False),
        sa.Column("jira_project_key", sa.String(), nullable=False),
        sa.Column("rally_project_name", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["migration_id"], ["migrations.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_id_mappings_migration_id", "id_mappings", ["migration_id"])
    op.create_index("ix_id_mappings_jira_key", "id_mappings", ["jira_key"])


def downgrade() -> None:
    op.drop_table("id_mappings")
    op.drop_table("migration_items")
    op.drop_table("migrations")
