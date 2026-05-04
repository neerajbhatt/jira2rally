import { createContext, useContext, useState, type ReactNode } from 'react';

interface AppState {
  isAuthenticated: boolean;
  jiraDisplayName: string;
  rallyDisplayName: string;
  selectedJiraProject: { key: string; name: string } | null;
  selectedRallyProject: { name: string; oid: string } | null;
  currentMigrationId: number | null;
}

interface AppContextType extends AppState {
  setAuthenticated: (jiraName: string, rallyName: string) => void;
  setJiraProject: (project: { key: string; name: string } | null) => void;
  setRallyProject: (project: { name: string; oid: string } | null) => void;
  setMigrationId: (id: number | null) => void;
  logout: () => void;
}

const AppContext = createContext<AppContextType | null>(null);

export function AppProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<AppState>({
    isAuthenticated: false,
    jiraDisplayName: '',
    rallyDisplayName: '',
    selectedJiraProject: null,
    selectedRallyProject: null,
    currentMigrationId: null,
  });

  const setAuthenticated = (jiraName: string, rallyName: string) => {
    setState((s) => ({
      ...s,
      isAuthenticated: true,
      jiraDisplayName: jiraName,
      rallyDisplayName: rallyName,
    }));
  };

  const setJiraProject = (project: { key: string; name: string } | null) => {
    setState((s) => ({ ...s, selectedJiraProject: project }));
  };

  const setRallyProject = (project: { name: string; oid: string } | null) => {
    setState((s) => ({ ...s, selectedRallyProject: project }));
  };

  const setMigrationId = (id: number | null) => {
    setState((s) => ({ ...s, currentMigrationId: id }));
  };

  const logout = () => {
    setState({
      isAuthenticated: false,
      jiraDisplayName: '',
      rallyDisplayName: '',
      selectedJiraProject: null,
      selectedRallyProject: null,
      currentMigrationId: null,
    });
  };

  return (
    <AppContext.Provider
      value={{ ...state, setAuthenticated, setJiraProject, setRallyProject, setMigrationId, logout }}
    >
      {children}
    </AppContext.Provider>
  );
}

export function useAppContext() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useAppContext must be used within AppProvider');
  return ctx;
}
