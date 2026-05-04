import { useMutation } from '@tanstack/react-query';
import { apiClient } from '../services/apiClient';
import type { ValidateRequest, ValidateResponse } from '../types/api';

export function useValidateTokens() {
  return useMutation({
    mutationFn: (data: ValidateRequest) =>
      apiClient.post<ValidateResponse>('/api/auth/validate', data),
  });
}

export function useLogout() {
  return useMutation({
    mutationFn: () => apiClient.delete<{ detail: string }>('/api/auth/session'),
  });
}
