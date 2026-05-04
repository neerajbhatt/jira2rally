import { Button, Card, Input, List, Spin, message } from 'antd';
import { CheckCircleFilled, SearchOutlined } from '@ant-design/icons';
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import WizardSteps from '../components/WizardSteps';
import { useAppContext } from '../context/AppContext';
import { useJiraProjects, useRallyProjects } from '../hooks/useProjects';

export default function ProjectsPage() {
  const navigate = useNavigate();
  const { isAuthenticated, selectedJiraProject, selectedRallyProject, setJiraProject, setRallyProject } =
    useAppContext();
  const [jiraSearch, setJiraSearch] = useState('');
  const [rallySearch, setRallySearch] = useState('');

  const { data: jiraProjects, isLoading: jiraLoading } = useJiraProjects(isAuthenticated);
  const { data: rallyProjects, isLoading: rallyLoading } = useRallyProjects(isAuthenticated);

  if (!isAuthenticated) {
    message.warning('Please authenticate first');
    navigate('/');
    return null;
  }

  const filteredJira = (jiraProjects || []).filter(
    (p) =>
      p.name.toLowerCase().includes(jiraSearch.toLowerCase()) ||
      p.key.toLowerCase().includes(jiraSearch.toLowerCase()),
  );

  const filteredRally = (rallyProjects || []).filter((p) =>
    p.name.toLowerCase().includes(rallySearch.toLowerCase()),
  );

  const canContinue = selectedJiraProject && selectedRallyProject;

  return (
    <div>
      <WizardSteps current={1} />

      <div style={{ display: 'flex', gap: 24 }}>
        {/* Jira Projects */}
        <Card title="Source: Jira Project" style={{ flex: 1 }}>
          <Input
            prefix={<SearchOutlined />}
            placeholder="Search projects..."
            value={jiraSearch}
            onChange={(e) => setJiraSearch(e.target.value)}
            style={{ marginBottom: 16 }}
          />
          {jiraLoading ? (
            <Spin style={{ display: 'block', textAlign: 'center', padding: 40 }} />
          ) : (
            <List
              dataSource={filteredJira}
              style={{ maxHeight: 400, overflow: 'auto' }}
              renderItem={(project) => {
                const isSelected = selectedJiraProject?.key === project.key;
                return (
                  <List.Item
                    onClick={() => setJiraProject({ key: project.key, name: project.name })}
                    style={{
                      cursor: 'pointer',
                      background: isSelected ? '#fff7e6' : 'transparent',
                      border: isSelected ? '1px solid #ffd591' : '1px solid transparent',
                      borderRadius: 6,
                      padding: '8px 12px',
                      marginBottom: 4,
                    }}
                  >
                    <List.Item.Meta
                      title={
                        <span>
                          {isSelected && <CheckCircleFilled style={{ color: '#FF612B', marginRight: 8 }} />}
                          {project.name}
                        </span>
                      }
                      description={project.key}
                    />
                  </List.Item>
                );
              }}
            />
          )}
        </Card>

        {/* Rally Projects */}
        <Card title="Destination: Rally Project" style={{ flex: 1 }}>
          <Input
            prefix={<SearchOutlined />}
            placeholder="Search projects..."
            value={rallySearch}
            onChange={(e) => setRallySearch(e.target.value)}
            style={{ marginBottom: 16 }}
          />
          {rallyLoading ? (
            <Spin style={{ display: 'block', textAlign: 'center', padding: 40 }} />
          ) : (
            <List
              dataSource={filteredRally}
              style={{ maxHeight: 400, overflow: 'auto' }}
              renderItem={(project) => {
                const isSelected = selectedRallyProject?.name === project.name;
                return (
                  <List.Item
                    onClick={() => setRallyProject({ name: project.name, oid: project.oid })}
                    style={{
                      cursor: 'pointer',
                      background: isSelected ? '#fff7e6' : 'transparent',
                      border: isSelected ? '1px solid #ffd591' : '1px solid transparent',
                      borderRadius: 6,
                      padding: '8px 12px',
                      marginBottom: 4,
                    }}
                  >
                    <List.Item.Meta
                      title={
                        <span>
                          {isSelected && <CheckCircleFilled style={{ color: '#FF612B', marginRight: 8 }} />}
                          {project.name}
                        </span>
                      }
                      description={project.state}
                    />
                  </List.Item>
                );
              }}
            />
          )}
        </Card>
      </div>

      <div style={{ textAlign: 'center', marginTop: 24 }}>
        <Button
          type="primary"
          size="large"
          disabled={!canContinue}
          onClick={() => navigate('/preview')}
        >
          Continue to Preview
        </Button>
      </div>
    </div>
  );
}
