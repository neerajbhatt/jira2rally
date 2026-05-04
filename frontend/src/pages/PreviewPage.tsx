import { Alert, Button, Card, Descriptions, Spin, Typography, message } from 'antd';
import { useNavigate } from 'react-router-dom';
import WizardSteps from '../components/WizardSteps';
import { useAppContext } from '../context/AppContext';
import { usePreview, useStartMigration } from '../hooks/useMigration';

const { Title, Text } = Typography;

const ENTITY_LABELS: Record<string, string> = {
  Sprint: 'Sprints (Iterations)',
  Epic: 'Epics (Features)',
  Story: 'Stories (User Stories)',
  Bug: 'Bugs (Defects)',
  Task: 'Tasks',
  'Sub-task': 'Sub-tasks (Tasks)',
};

export default function PreviewPage() {
  const navigate = useNavigate();
  const { isAuthenticated, selectedJiraProject, selectedRallyProject, setMigrationId } = useAppContext();
  const startMigration = useStartMigration();

  const jiraKey = selectedJiraProject?.key || '';
  const rallyName = selectedRallyProject?.name || '';

  const { data: preview, isLoading } = usePreview(jiraKey, rallyName, isAuthenticated && !!jiraKey && !!rallyName);

  if (!isAuthenticated || !selectedJiraProject || !selectedRallyProject) {
    message.warning('Please select projects first');
    navigate('/projects');
    return null;
  }

  const handleStartMigration = () => {
    startMigration.mutate(
      { jira_project_key: jiraKey, rally_project_name: rallyName },
      {
        onSuccess: (data) => {
          setMigrationId(data.id);
          navigate(`/migration/${data.id}`);
        },
        onError: (error: unknown) => {
          const err = error as { detail?: string };
          message.error(err.detail || 'Failed to start migration');
        },
      },
    );
  };

  return (
    <div>
      <WizardSteps current={2} />

      <Card style={{ maxWidth: 640, margin: '0 auto' }}>
        <Title level={3} style={{ textAlign: 'center', marginBottom: 8 }}>
          Migration Preview
        </Title>
        <Text type="secondary" style={{ display: 'block', textAlign: 'center', marginBottom: 24 }}>
          {selectedJiraProject.name} ({jiraKey}) → {selectedRallyProject.name}
        </Text>

        {isLoading ? (
          <Spin style={{ display: 'block', textAlign: 'center', padding: 40 }} />
        ) : preview ? (
          <>
            {preview.previous_migration_items > 0 && (
              <Alert
                type="info"
                showIcon
                style={{ marginBottom: 16 }}
                message="Previous migration detected"
                description={`${preview.previous_migration_items} items were previously migrated. ${preview.new_items} new items will be migrated.`}
              />
            )}

            <Descriptions bordered column={1} size="middle">
              {Object.entries(preview.counts).map(([type, count]) => (
                <Descriptions.Item key={type} label={ENTITY_LABELS[type] || type}>
                  <Text strong>{count}</Text>
                </Descriptions.Item>
              ))}
              <Descriptions.Item label="Total Items">
                <Text strong style={{ fontSize: 16 }}>
                  {preview.total_items}
                </Text>
              </Descriptions.Item>
            </Descriptions>

            <div style={{ textAlign: 'center', marginTop: 24 }}>
              <Button
                type="primary"
                size="large"
                onClick={handleStartMigration}
                loading={startMigration.isPending}
              >
                {preview.previous_migration_items > 0
                  ? `Migrate ${preview.new_items} New Items`
                  : 'Start Migration'}
              </Button>
            </div>
          </>
        ) : (
          <Text type="secondary">Unable to load preview</Text>
        )}
      </Card>
    </div>
  );
}
