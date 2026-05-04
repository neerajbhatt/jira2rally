"""Migration engine: orchestrates extract → transform → load across all entity types."""

import time
from datetime import datetime

import structlog
from sqlmodel import Session, select

from app.core.database import engine
from app.core.security import decrypt_token
from app.models.id_mapping import IDMapping
from app.models.migration import Migration
from app.models.migration_item import MigrationItem
from app.services import entity_mapper, jira_client, rally_client

logger = structlog.get_logger()

MAX_RETRIES = 3
RETRY_DELAYS = [1, 2, 4]  # exponential backoff


def _retry_with_backoff(func, *args, migration_id: int, item_key: str, **kwargs):
    """Execute func with retry + exponential backoff. Returns result or raises."""
    last_error = None
    for attempt in range(MAX_RETRIES):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            last_error = e
            if attempt < MAX_RETRIES - 1:
                delay = RETRY_DELAYS[attempt]
                logger.warning(
                    "retry_attempt",
                    migration_id=migration_id,
                    item_key=item_key,
                    attempt=attempt + 1,
                    delay=delay,
                    error=str(e),
                )
                time.sleep(delay)
    raise last_error


def run_migration(migration_id: int) -> None:
    """Main migration entry point. Runs as a BackgroundTask."""
    log = logger.bind(migration_id=migration_id)
    log.info("migration_started")

    with Session(engine) as session:
        migration = session.get(Migration, migration_id)
        if not migration:
            log.error("migration_not_found")
            return

        migration.status = "in_progress"
        migration.started_at = datetime.utcnow()
        session.add(migration)
        session.commit()

        try:
            jira_token = decrypt_token(migration.encrypted_jira_token)
            rally_token = decrypt_token(migration.encrypted_rally_token)
            jira_email = decrypt_token(migration.encrypted_jira_email)
        except Exception as e:
            log.error("token_decrypt_failed", error=str(e))
            migration.status = "failed"
            migration.completed_at = datetime.utcnow()
            session.add(migration)
            session.commit()
            return

        project_key = migration.jira_project_key
        project_name = migration.rally_project_name

        rally = rally_client.get_rally_client(rally_token, project_name)

        # Count total items for progress tracking
        counts = jira_client.scan_project(jira_email, jira_token, project_key)
        total = sum(counts.values())
        migration.total_items = total
        session.add(migration)
        session.commit()

        # Phase 1: Iterations (from Sprints)
        _migrate_iterations(session, migration, jira_email, jira_token, project_key, rally, log)

        # Phase 2: Features (from Epics)
        _migrate_features(session, migration, jira_email, jira_token, project_key, rally, log)

        # Phase 3: User Stories
        _migrate_user_stories(session, migration, jira_email, jira_token, project_key, rally, log)

        # Phase 4: Defects (from Bugs)
        _migrate_defects(session, migration, jira_email, jira_token, project_key, rally, log)

        # Phase 5: Tasks
        _migrate_tasks(session, migration, jira_email, jira_token, project_key, rally, log)

        # Complete
        migration.status = "completed"
        migration.completed_at = datetime.utcnow()
        migration.current_entity_type = None
        migration.current_item_key = None

        # Delete encrypted tokens on completion
        migration.encrypted_jira_token = None
        migration.encrypted_rally_token = None
        migration.encrypted_jira_email = None

        session.add(migration)
        session.commit()
        log.info("migration_completed")


def _is_already_migrated(session: Session, migration_id: int, jira_key: str) -> bool:
    """Check if an item was already migrated (idempotency)."""
    existing = session.exec(
        select(IDMapping).where(
            IDMapping.jira_key == jira_key,
            IDMapping.migration_id == migration_id,
        )
    ).first()
    return existing is not None


def _is_previously_migrated(session: Session, jira_key: str, jira_project_key: str, rally_project_name: str) -> bool:
    """Check if item was migrated in any previous migration for same project pair."""
    existing = session.exec(
        select(IDMapping).where(
            IDMapping.jira_key == jira_key,
            IDMapping.jira_project_key == jira_project_key,
            IDMapping.rally_project_name == rally_project_name,
        )
    ).first()
    return existing is not None


def _record_success(
    session: Session, migration: Migration, jira_key: str, rally_oid: str, entity_type: str,
) -> None:
    item = MigrationItem(
        migration_id=migration.id,
        jira_key=jira_key,
        rally_oid=rally_oid,
        entity_type=entity_type,
        status="success",
        updated_at=datetime.utcnow(),
    )
    session.add(item)

    mapping = IDMapping(
        migration_id=migration.id,
        jira_key=jira_key,
        rally_oid=rally_oid,
        entity_type=entity_type,
        jira_project_key=migration.jira_project_key,
        rally_project_name=migration.rally_project_name,
    )
    session.add(mapping)
    session.commit()


def _record_failure(
    session: Session, migration: Migration, jira_key: str, entity_type: str, error: str,
) -> None:
    item = MigrationItem(
        migration_id=migration.id,
        jira_key=jira_key,
        entity_type=entity_type,
        status="failed",
        error_message=error,
        updated_at=datetime.utcnow(),
    )
    session.add(item)
    session.commit()


def _record_skip(
    session: Session, migration: Migration, jira_key: str, entity_type: str, reason: str,
) -> None:
    item = MigrationItem(
        migration_id=migration.id,
        jira_key=jira_key,
        entity_type=entity_type,
        status="skipped",
        skip_reason=reason,
        updated_at=datetime.utcnow(),
    )
    session.add(item)
    session.commit()


def _get_rally_oid(session: Session, jira_key: str, jira_project_key: str, rally_project_name: str) -> str | None:
    """Look up Rally OID for a previously migrated Jira item."""
    mapping = session.exec(
        select(IDMapping).where(
            IDMapping.jira_key == jira_key,
            IDMapping.jira_project_key == jira_project_key,
            IDMapping.rally_project_name == rally_project_name,
        )
    ).first()
    return mapping.rally_oid if mapping else None


def _migrate_iterations(session, migration, jira_email, jira_token, project_key, rally, log):
    migration.current_entity_type = "Iteration"
    session.add(migration)
    session.commit()

    sprints = jira_client.extract_sprints(jira_email, jira_token, project_key)
    log.info("phase_started", phase="Iteration", count=len(sprints))

    for sprint in sprints:
        jira_key = f"sprint-{sprint['id']}"
        migration.current_item_key = jira_key
        session.add(migration)
        session.commit()

        if _is_previously_migrated(session, jira_key, project_key, migration.rally_project_name):
            _record_skip(session, migration, jira_key, "Iteration", "Already migrated")
            continue

        try:
            rally_oid = _retry_with_backoff(
                rally_client.create_iteration,
                rally,
                sprint["name"],
                sprint.get("start_date"),
                sprint.get("end_date"),
                migration_id=migration.id,
                item_key=jira_key,
            )
            _record_success(session, migration, jira_key, rally_oid, "Iteration")
            log.info("item_migrated", jira_key=jira_key, rally_oid=rally_oid, entity_type="Iteration")
        except Exception as e:
            _record_failure(session, migration, jira_key, "Iteration", str(e))
            log.error("item_failed", jira_key=jira_key, entity_type="Iteration", error=str(e))


def _migrate_features(session, migration, jira_email, jira_token, project_key, rally, log):
    migration.current_entity_type = "Feature"
    session.add(migration)
    session.commit()

    epics = jira_client.extract_issues(jira_email, jira_token, project_key, "Epic")
    log.info("phase_started", phase="Feature", count=len(epics))

    for epic in epics:
        jira_key = epic["key"]
        migration.current_item_key = jira_key
        session.add(migration)
        session.commit()

        if _is_previously_migrated(session, jira_key, project_key, migration.rally_project_name):
            _record_skip(session, migration, jira_key, "Feature", "Already migrated")
            continue

        try:
            rally_oid = _retry_with_backoff(
                rally_client.create_feature,
                rally,
                epic["summary"],
                epic.get("description", ""),
                migration_id=migration.id,
                item_key=jira_key,
            )
            _record_success(session, migration, jira_key, rally_oid, "Feature")
            log.info("item_migrated", jira_key=jira_key, rally_oid=rally_oid, entity_type="Feature")
        except Exception as e:
            _record_failure(session, migration, jira_key, "Feature", str(e))
            log.error("item_failed", jira_key=jira_key, entity_type="Feature", error=str(e))


def _migrate_user_stories(session, migration, jira_email, jira_token, project_key, rally, log):
    migration.current_entity_type = "UserStory"
    session.add(migration)
    session.commit()

    stories = jira_client.extract_issues(jira_email, jira_token, project_key, "Story")
    log.info("phase_started", phase="UserStory", count=len(stories))

    for story in stories:
        jira_key = story["key"]
        migration.current_item_key = jira_key
        session.add(migration)
        session.commit()

        if _is_previously_migrated(session, jira_key, project_key, migration.rally_project_name):
            _record_skip(session, migration, jira_key, "UserStory", "Already migrated")
            continue

        feature_oid = None
        if story.get("parent_key"):
            feature_oid = _get_rally_oid(session, story["parent_key"], project_key, migration.rally_project_name)

        iteration_oid = None
        if story.get("sprint_id"):
            sprint_key = f"sprint-{story['sprint_id']}"
            iteration_oid = _get_rally_oid(session, sprint_key, project_key, migration.rally_project_name)

        try:
            rally_oid = _retry_with_backoff(
                rally_client.create_user_story,
                rally,
                story["summary"],
                story.get("description", ""),
                plan_estimate=story.get("story_points"),
                schedule_state=entity_mapper.map_status(story.get("status")),
                priority=entity_mapper.map_priority(story.get("priority")),
                owner_email=story.get("assignee"),
                tags=story.get("labels"),
                feature_oid=feature_oid,
                iteration_oid=iteration_oid,
                migration_id=migration.id,
                item_key=jira_key,
            )
            _record_success(session, migration, jira_key, rally_oid, "UserStory")
            log.info("item_migrated", jira_key=jira_key, rally_oid=rally_oid, entity_type="UserStory")
        except Exception as e:
            _record_failure(session, migration, jira_key, "UserStory", str(e))
            log.error("item_failed", jira_key=jira_key, entity_type="UserStory", error=str(e))


def _migrate_defects(session, migration, jira_email, jira_token, project_key, rally, log):
    migration.current_entity_type = "Defect"
    session.add(migration)
    session.commit()

    bugs = jira_client.extract_issues(jira_email, jira_token, project_key, "Bug")
    log.info("phase_started", phase="Defect", count=len(bugs))

    for bug in bugs:
        jira_key = bug["key"]
        migration.current_item_key = jira_key
        session.add(migration)
        session.commit()

        if _is_previously_migrated(session, jira_key, project_key, migration.rally_project_name):
            _record_skip(session, migration, jira_key, "Defect", "Already migrated")
            continue

        iteration_oid = None
        if bug.get("sprint_id"):
            sprint_key = f"sprint-{bug['sprint_id']}"
            iteration_oid = _get_rally_oid(session, sprint_key, project_key, migration.rally_project_name)

        try:
            rally_oid = _retry_with_backoff(
                rally_client.create_defect,
                rally,
                bug["summary"],
                bug.get("description", ""),
                priority=entity_mapper.map_priority(bug.get("priority")),
                schedule_state=entity_mapper.map_status(bug.get("status")),
                owner_email=bug.get("assignee"),
                iteration_oid=iteration_oid,
                migration_id=migration.id,
                item_key=jira_key,
            )
            _record_success(session, migration, jira_key, rally_oid, "Defect")
            log.info("item_migrated", jira_key=jira_key, rally_oid=rally_oid, entity_type="Defect")
        except Exception as e:
            _record_failure(session, migration, jira_key, "Defect", str(e))
            log.error("item_failed", jira_key=jira_key, entity_type="Defect", error=str(e))


def _migrate_tasks(session, migration, jira_email, jira_token, project_key, rally, log):
    migration.current_entity_type = "Task"
    session.add(migration)
    session.commit()

    # Extract both Task and Sub-task types
    tasks = jira_client.extract_issues(jira_email, jira_token, project_key, "Task")
    subtasks = jira_client.extract_issues(jira_email, jira_token, project_key, "Sub-task")
    all_tasks = tasks + subtasks
    log.info("phase_started", phase="Task", count=len(all_tasks))

    for task in all_tasks:
        jira_key = task["key"]
        migration.current_item_key = jira_key
        session.add(migration)
        session.commit()

        if _is_previously_migrated(session, jira_key, project_key, migration.rally_project_name):
            _record_skip(session, migration, jira_key, "Task", "Already migrated")
            continue

        # Link to parent story if it was migrated
        work_product_oid = None
        if task.get("parent_key"):
            work_product_oid = _get_rally_oid(session, task["parent_key"], project_key, migration.rally_project_name)
            if not work_product_oid:
                _record_skip(session, migration, jira_key, "Task", "Parent story not migrated")
                continue

        try:
            rally_oid = _retry_with_backoff(
                rally_client.create_task,
                rally,
                task["summary"],
                task.get("description", ""),
                work_product_oid=work_product_oid,
                owner_email=task.get("assignee"),
                migration_id=migration.id,
                item_key=jira_key,
            )
            _record_success(session, migration, jira_key, rally_oid, "Task")
            log.info("item_migrated", jira_key=jira_key, rally_oid=rally_oid, entity_type="Task")
        except Exception as e:
            _record_failure(session, migration, jira_key, "Task", str(e))
            log.error("item_failed", jira_key=jira_key, entity_type="Task", error=str(e))


def retry_failed_items(migration_id: int) -> None:
    """Retry only failed items for a given migration."""
    log = logger.bind(migration_id=migration_id)
    log.info("retry_started")

    with Session(engine) as session:
        migration = session.get(Migration, migration_id)
        if not migration:
            log.error("migration_not_found")
            return

        # Need tokens — they may have been cleared after completion
        if not migration.encrypted_jira_token or not migration.encrypted_rally_token:
            log.error("tokens_not_available", detail="Tokens were deleted after migration completed. Cannot retry.")
            return

        migration.status = "in_progress"
        migration.started_at = datetime.utcnow()
        migration.completed_at = None
        session.add(migration)
        session.commit()

        try:
            jira_token = decrypt_token(migration.encrypted_jira_token)
            rally_token = decrypt_token(migration.encrypted_rally_token)
            jira_email = decrypt_token(migration.encrypted_jira_email)
        except Exception as e:
            log.error("token_decrypt_failed", error=str(e))
            migration.status = "failed"
            session.add(migration)
            session.commit()
            return

        rally = rally_client.get_rally_client(rally_token, migration.rally_project_name)

        # Get all failed items
        failed_items = session.exec(
            select(MigrationItem).where(
                MigrationItem.migration_id == migration_id,
                MigrationItem.status == "failed",
            )
        ).all()

        log.info("retry_items_count", count=len(failed_items))

        for item in failed_items:
            migration.current_entity_type = item.entity_type
            migration.current_item_key = item.jira_key
            session.add(migration)
            session.commit()

            try:
                rally_oid = _retry_entity(
                    rally, item.entity_type, item.jira_key, migration, session, jira_email, jira_token, log
                )
                if rally_oid:
                    item.status = "success"
                    item.rally_oid = rally_oid
                    item.error_message = None
                    item.updated_at = datetime.utcnow()
                    session.add(item)

                    mapping = IDMapping(
                        migration_id=migration.id,
                        jira_key=item.jira_key,
                        rally_oid=rally_oid,
                        entity_type=item.entity_type,
                        jira_project_key=migration.jira_project_key,
                        rally_project_name=migration.rally_project_name,
                    )
                    session.add(mapping)
                    session.commit()
                    log.info("retry_item_success", jira_key=item.jira_key)
            except Exception as e:
                item.error_message = str(e)
                item.updated_at = datetime.utcnow()
                session.add(item)
                session.commit()
                log.error("retry_item_failed", jira_key=item.jira_key, error=str(e))

        migration.status = "completed"
        migration.completed_at = datetime.utcnow()
        migration.current_entity_type = None
        migration.current_item_key = None
        session.add(migration)
        session.commit()
        log.info("retry_completed")


def _retry_entity(rally, entity_type, jira_key, migration, session, jira_email, jira_token, log):
    """Retry a single failed item based on its entity type."""
    project_key = migration.jira_project_key

    if entity_type == "Iteration":
        sprints = jira_client.extract_sprints(jira_email, jira_token, project_key)
        sprint_id = jira_key.replace("sprint-", "")
        for s in sprints:
            if str(s["id"]) == sprint_id:
                return _retry_with_backoff(
                    rally_client.create_iteration, rally, s["name"], s.get("start_date"), s.get("end_date"),
                    migration_id=migration.id, item_key=jira_key,
                )
    elif entity_type == "Feature":
        issues = jira_client.extract_issues(jira_email, jira_token, project_key, "Epic")
        for issue in issues:
            if issue["key"] == jira_key:
                return _retry_with_backoff(
                    rally_client.create_feature, rally, issue["summary"], issue.get("description", ""),
                    migration_id=migration.id, item_key=jira_key,
                )
    elif entity_type == "UserStory":
        issues = jira_client.extract_issues(jira_email, jira_token, project_key, "Story")
        for issue in issues:
            if issue["key"] == jira_key:
                feature_oid = _get_rally_oid(session, issue.get("parent_key", ""), project_key, migration.rally_project_name) if issue.get("parent_key") else None
                iteration_oid = _get_rally_oid(session, f"sprint-{issue['sprint_id']}", project_key, migration.rally_project_name) if issue.get("sprint_id") else None
                return _retry_with_backoff(
                    rally_client.create_user_story, rally, issue["summary"], issue.get("description", ""),
                    plan_estimate=issue.get("story_points"), schedule_state=entity_mapper.map_status(issue.get("status")),
                    priority=entity_mapper.map_priority(issue.get("priority")), owner_email=issue.get("assignee"),
                    tags=issue.get("labels"), feature_oid=feature_oid, iteration_oid=iteration_oid,
                    migration_id=migration.id, item_key=jira_key,
                )
    elif entity_type == "Defect":
        issues = jira_client.extract_issues(jira_email, jira_token, project_key, "Bug")
        for issue in issues:
            if issue["key"] == jira_key:
                iteration_oid = _get_rally_oid(session, f"sprint-{issue['sprint_id']}", project_key, migration.rally_project_name) if issue.get("sprint_id") else None
                return _retry_with_backoff(
                    rally_client.create_defect, rally, issue["summary"], issue.get("description", ""),
                    priority=entity_mapper.map_priority(issue.get("priority")), schedule_state=entity_mapper.map_status(issue.get("status")),
                    owner_email=issue.get("assignee"), iteration_oid=iteration_oid,
                    migration_id=migration.id, item_key=jira_key,
                )
    elif entity_type == "Task":
        for issue_type in ["Task", "Sub-task"]:
            issues = jira_client.extract_issues(jira_email, jira_token, project_key, issue_type)
            for issue in issues:
                if issue["key"] == jira_key:
                    work_product_oid = _get_rally_oid(session, issue.get("parent_key", ""), project_key, migration.rally_project_name) if issue.get("parent_key") else None
                    return _retry_with_backoff(
                        rally_client.create_task, rally, issue["summary"], issue.get("description", ""),
                        work_product_oid=work_product_oid, owner_email=issue.get("assignee"),
                        migration_id=migration.id, item_key=jira_key,
                    )
    return None
