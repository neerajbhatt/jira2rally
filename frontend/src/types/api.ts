export interface HealthResponse {
  status: string;
}

export interface ErrorResponse {
  detail: string;
  code?: string;
  field?: string;
}

export interface ValidateRequest {
  jira_email: string;
  jira_token: string;
  rally_api_key: string;
}

export interface ValidateResponse {
  jira: { valid: boolean; display_name?: string; error?: string };
  rally: { valid: boolean; display_name?: string; error?: string };
  session_created: boolean;
}

export interface JiraProject {
  key: string;
  name: string;
  lead: string;
}

export interface RallyProject {
  name: string;
  oid: string;
  state: string;
}

export interface PreviewResponse {
  counts: Record<string, number>;
  total_items: number;
  previous_migration_items: number;
  new_items: number;
}

export interface StartMigrationRequest {
  jira_project_key: string;
  rally_project_name: string;
}

export interface StartMigrationResponse {
  id: number;
  status: string;
}

export interface EntityProgress {
  completed: number;
  total: number;
  failed: number;
  skipped: number;
  success: number;
}

export interface MigrationStatusResponse {
  id: number;
  status: string;
  jira_project_key: string;
  rally_project_name: string;
  created_at: string | null;
  started_at: string | null;
  completed_at: string | null;
  current_entity_type: string | null;
  current_item_key: string | null;
  progress: {
    overall: { completed: number; total: number };
    by_entity_type: Record<string, EntityProgress>;
  };
}

export interface ReportTotals {
  total: number;
  success: number;
  failed: number;
  skipped: number;
}

export interface FailedItem {
  jira_key: string;
  entity_type: string;
  error_message: string;
}

export interface SkippedItem {
  jira_key: string;
  entity_type: string;
  skip_reason: string;
}

export interface MigrationReportResponse {
  migration_id: number;
  status: string;
  jira_project_key: string;
  rally_project_name: string;
  totals: ReportTotals;
  by_entity_type: Record<string, ReportTotals>;
  failed_items: FailedItem[];
  skipped_items: SkippedItem[];
}
