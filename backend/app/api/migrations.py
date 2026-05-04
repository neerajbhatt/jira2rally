from datetime import datetime

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import Session, func, select

from app.core.database import get_session as get_db_session
from app.core.dependencies import get_current_session
from app.core.security import encrypt_token
from app.models.id_mapping import IDMapping
from app.models.migration import Migration
from app.models.migration_item import MigrationItem
from app.services import jira_client, migration_engine

router = APIRouter(prefix="/api/migrations", tags=["migrations"])


class StartMigrationRequest(BaseModel):
    jira_project_key: str
    rally_project_name: str


class PreviewResponse(BaseModel):
    counts: dict[str, int]
    previous_migration_items: int
    new_items: int


# --- Preview ---


@router.get("/preview")
def preview_migration(
    jira_project_key: str,
    rally_project_name: str,
    session: dict = Depends(get_current_session),
    db: Session = Depends(get_db_session),
):
    counts = jira_client.scan_project(
        email=session["jira_email"],
        token=session["jira_token"],
        project_key=jira_project_key,
    )

    total_jira_items = sum(counts.values())

    # Check for previous migrations
    previous_count = db.exec(
        select(func.count(IDMapping.id)).where(
            IDMapping.jira_project_key == jira_project_key,
            IDMapping.rally_project_name == rally_project_name,
        )
    ).one()

    return {
        "counts": counts,
        "total_items": total_jira_items,
        "previous_migration_items": previous_count,
        "new_items": max(0, total_jira_items - previous_count),
    }


# --- Start Migration ---


@router.post("")
def start_migration(
    body: StartMigrationRequest,
    background_tasks: BackgroundTasks,
    session: dict = Depends(get_current_session),
    db: Session = Depends(get_db_session),
):
    migration = Migration(
        status="pending",
        jira_project_key=body.jira_project_key,
        rally_project_name=body.rally_project_name,
        encrypted_jira_token=encrypt_token(session["jira_token"]),
        encrypted_rally_token=encrypt_token(session["rally_token"]),
        encrypted_jira_email=encrypt_token(session["jira_email"]),
        created_at=datetime.utcnow(),
    )
    db.add(migration)
    db.commit()
    db.refresh(migration)

    background_tasks.add_task(migration_engine.run_migration, migration.id)

    return {"id": migration.id, "status": migration.status}


# --- Get Status (polled by frontend) ---


@router.get("/{migration_id}")
def get_migration_status(
    migration_id: int,
    db: Session = Depends(get_db_session),
):
    migration = db.get(Migration, migration_id)
    if not migration:
        raise HTTPException(status_code=404, detail="Migration not found")

    # Build per-entity-type progress from migration_items
    entity_types = ["Iteration", "Feature", "UserStory", "Defect", "Task"]
    by_entity_type = {}
    overall_completed = 0
    overall_total = 0

    for et in entity_types:
        items = db.exec(
            select(MigrationItem).where(
                MigrationItem.migration_id == migration_id,
                MigrationItem.entity_type == et,
            )
        ).all()

        completed = sum(1 for i in items if i.status in ("success", "failed", "skipped"))
        failed = sum(1 for i in items if i.status == "failed")
        skipped = sum(1 for i in items if i.status == "skipped")
        success = sum(1 for i in items if i.status == "success")
        total = len(items)

        by_entity_type[et] = {
            "completed": completed,
            "total": total,
            "failed": failed,
            "skipped": skipped,
            "success": success,
        }
        overall_completed += completed
        overall_total += total

    # Use migration.total_items if available (it includes items not yet inserted as MigrationItems)
    if migration.total_items and migration.total_items > overall_total:
        overall_total = migration.total_items

    return {
        "id": migration.id,
        "status": migration.status,
        "jira_project_key": migration.jira_project_key,
        "rally_project_name": migration.rally_project_name,
        "created_at": migration.created_at.isoformat() if migration.created_at else None,
        "started_at": migration.started_at.isoformat() if migration.started_at else None,
        "completed_at": migration.completed_at.isoformat() if migration.completed_at else None,
        "current_entity_type": migration.current_entity_type,
        "current_item_key": migration.current_item_key,
        "progress": {
            "overall": {"completed": overall_completed, "total": overall_total},
            "by_entity_type": by_entity_type,
        },
    }


# --- Report ---


@router.get("/{migration_id}/report")
def get_migration_report(
    migration_id: int,
    db: Session = Depends(get_db_session),
):
    migration = db.get(Migration, migration_id)
    if not migration:
        raise HTTPException(status_code=404, detail="Migration not found")

    items = db.exec(
        select(MigrationItem).where(MigrationItem.migration_id == migration_id)
    ).all()

    entity_types = ["Iteration", "Feature", "UserStory", "Defect", "Task"]
    summary = {}
    failed_items = []
    skipped_items = []

    for et in entity_types:
        et_items = [i for i in items if i.entity_type == et]
        summary[et] = {
            "success": sum(1 for i in et_items if i.status == "success"),
            "failed": sum(1 for i in et_items if i.status == "failed"),
            "skipped": sum(1 for i in et_items if i.status == "skipped"),
            "total": len(et_items),
        }

    for item in items:
        if item.status == "failed":
            failed_items.append({
                "jira_key": item.jira_key,
                "entity_type": item.entity_type,
                "error_message": item.error_message,
            })
        elif item.status == "skipped":
            skipped_items.append({
                "jira_key": item.jira_key,
                "entity_type": item.entity_type,
                "skip_reason": item.skip_reason,
            })

    total_items = len(items)
    total_success = sum(1 for i in items if i.status == "success")
    total_failed = sum(1 for i in items if i.status == "failed")
    total_skipped = sum(1 for i in items if i.status == "skipped")

    return {
        "migration_id": migration.id,
        "status": migration.status,
        "jira_project_key": migration.jira_project_key,
        "rally_project_name": migration.rally_project_name,
        "totals": {
            "total": total_items,
            "success": total_success,
            "failed": total_failed,
            "skipped": total_skipped,
        },
        "by_entity_type": summary,
        "failed_items": failed_items,
        "skipped_items": skipped_items,
    }


# --- Retry ---


@router.post("/{migration_id}/retry")
def retry_failed(
    migration_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db_session),
):
    migration = db.get(Migration, migration_id)
    if not migration:
        raise HTTPException(status_code=404, detail="Migration not found")

    # Check there are failed items to retry
    failed_count = db.exec(
        select(func.count(MigrationItem.id)).where(
            MigrationItem.migration_id == migration_id,
            MigrationItem.status == "failed",
        )
    ).one()

    if failed_count == 0:
        raise HTTPException(status_code=400, detail="No failed items to retry")

    if not migration.encrypted_jira_token or not migration.encrypted_rally_token:
        raise HTTPException(
            status_code=400,
            detail="Tokens were deleted after migration completed. Please start a new migration.",
        )

    background_tasks.add_task(migration_engine.retry_failed_items, migration_id)

    return {"id": migration.id, "status": "retrying", "failed_items": failed_count}
