import { useQuery } from '@tanstack/react-query';
import { apiClient } from '../services/apiClient';
import type { JiraProject, RallyProject } from '../types/api';

export function useJiraProjects(enabled: boolean) {
  return useQuery({
    queryKey: ['jiraProjects'],
    queryFn: () => apiClient.get<{ projects: JiraProject[] }>('/api/projects/jira'),
    enabled,
    select: (data) => data.projects,
  });
}

export function useRallyProjects(enabled: boolean) {
  return useQuery({
    queryKey: ['rallyProjects'],
    queryFn: () => apiClient.get<{ projects: RallyProject[] }>('/api/projects/rally'),
    enabled,
    select: (data) => data.projects,
  });
}
