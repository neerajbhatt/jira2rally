import { Button, Layout as AntLayout, Typography } from 'antd';
import { LogoutOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useAppContext } from '../context/AppContext';
import { useLogout } from '../hooks/useAuth';
import type { ReactNode } from 'react';

const { Header, Content } = AntLayout;
const { Title } = Typography;

export default function Layout({ children }: { children: ReactNode }) {
  const { isAuthenticated, logout: clearSession } = useAppContext();
  const logoutMutation = useLogout();
  const navigate = useNavigate();

  const handleLogout = () => {
    logoutMutation.mutate(undefined, {
      onSettled: () => {
        clearSession();
        navigate('/');
      },
    });
  };

  return (
    <AntLayout style={{ minHeight: '100vh', background: '#fff' }}>
      <Header
        style={{
          background: '#fff',
          borderBottom: '1px solid #E0E0E0',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '0 24px',
        }}
      >
        <Title
          level={4}
          style={{ margin: 0, color: '#FF612B', cursor: 'pointer' }}
          onClick={() => navigate('/')}
        >
          jira2rally
        </Title>
        {isAuthenticated && (
          <Button icon={<LogoutOutlined />} onClick={handleLogout} type="text">
            Logout
          </Button>
        )}
      </Header>
      <Content style={{ maxWidth: 1024, margin: '0 auto', width: '100%', padding: '24px' }}>
        {children}
      </Content>
    </AntLayout>
  );
}
