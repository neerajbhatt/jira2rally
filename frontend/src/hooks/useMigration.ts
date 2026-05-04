import { useMutation, useQuery } from '@tanstack/react-query';
import { apiClient } from '../services/apiClient';
import type {
  MigrationReportResponse,
  MigrationStatusResponse,
  PreviewResponse,
  StartMigrationRequest,
  StartMigrationResponse,
} from '../types/api';

const POLL_INTERVAL_MS = 5000;

export function usePreview(jiraProjectKey: string, rallyProjectName: string, enabled: boolean) {
  return useQuery({
    queryKey: ['preview', jiraProjectKey, rallyProjectName],
    queryFn: () =>
      apiClient.get<PreviewResponse>(
        `/api/migrations/preview?jira_project_key=${encodeURIComponent(jiraProjectKey)}&rally_project_name=${encodeURIComponent(rallyProjectName)}`
      ),
    enabled,
  });
}

export function useStartMigration() {
  return useMutation({
    mutationFn: (data: StartMigrationRequest) =>
      apiClient.post<StartMigrationResponse>('/api/migrations', data),
  });
}

export function useMigrationStatus(migrationId: number | null) {
  return useQuery({
    queryKey: ['migrationStatus', migrationId],
    queryFn: () => apiClient.get<MigrationStatusResponse>(`/api/migrations/${migrationId}`),
    enabled: migrationId !== null,
    refetchInterval: (query) => {
      const status = query.state.data?.status;
      if (status === 'completed' || status === 'failed') return false;
      return POLL_INTERVAL_MS;
    },
  });
}

export function useMigrationReport(migrationId: number | null, enabled: boolean) {
  return useQuery({
    queryKey: ['migrationReport', migrationId],
    queryFn: () => apiClient.get<MigrationReportResponse>(`/api/migrations/${migrationId}/report`),
    enabled: enabled && migrationId !== null,
  });
}

export function useRetryFailed() {
  return useMutation({
    mutationFn: (migrationId: number) =>
      apiClient.post<{ id: number; status: string; failed_items: number }>(
        `/api/migrations/${migrationId}/retry`
      ),
  });
}
