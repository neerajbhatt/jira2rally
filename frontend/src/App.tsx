import { ConfigProvider } from 'antd';
import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AppProvider } from './context/AppContext';
import Layout from './components/Layout';
import AuthPage from './pages/AuthPage';
import ProjectsPage from './pages/ProjectsPage';
import PreviewPage from './pages/PreviewPage';
import MigrationPage from './pages/MigrationPage';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      staleTime: 30_000,
    },
  },
});

const theme = {
  token: {
    colorPrimary: '#FF612B',
  },
};

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <ConfigProvider theme={theme}>
        <BrowserRouter>
          <AppProvider>
            <Layout>
              <Routes>
                <Route path="/" element={<AuthPage />} />
                <Route path="/projects" element={<ProjectsPage />} />
                <Route path="/preview" element={<PreviewPage />} />
                <Route path="/migration/:id" element={<MigrationPage />} />
              </Routes>
            </Layout>
          </AppProvider>
        </BrowserRouter>
      </ConfigProvider>
    </QueryClientProvider>
  );
}

export default App;
