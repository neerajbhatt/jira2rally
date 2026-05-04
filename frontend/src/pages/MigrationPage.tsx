import { Button, Card, Progress, Spin, Table, Typography, message } from 'antd';
import { SyncOutlined } from '@ant-design/icons';
import { useParams } from 'react-router-dom';
import WizardSteps from '../components/WizardSteps';
import HeroBar from '../components/HeroBar';
import EntityProgress from '../components/EntityProgress';
import { useMigrationStatus, useMigrationReport, useRetryFailed } from '../hooks/useMigration';
import type { FailedItem, SkippedItem } from '../types/api';

const { Title, Text } = Typography;

const ENTITY_ORDER = ['Iteration', 'Feature', 'UserStory', 'Defect', 'Task'];

export default function MigrationPage() {
  const { id } = useParams<{ id: string }>();
  const migrationId = id ? parseInt(id, 10) : null;

  const { data: status, isLoading: statusLoading } = useMigrationStatus(migrationId);
  const isCompleted = status?.status === 'completed' || status?.status === 'failed';
  const { data: report } = useMigrationReport(migrationId, isCompleted);
  const retryMutation = useRetryFailed();

  if (statusLoading || !status) {
    return (
      <div>
        <WizardSteps current={3} />
        <Spin style={{ display: 'block', textAlign: 'center', padding: 80 }} size="large" />
      </div>
    );
  }

  const overallPercent =
    status.progress.overall.total > 0
      ? Math.round((status.progress.overall.completed / status.progress.overall.total) * 100)
      : 0;

  const handleRetry = () => {
    if (!migrationId) return;
    retryMutation.mutate(migrationId, {
      onSuccess: () => {
        message.success('Retrying failed items...');
      },
      onError: (error: unknown) => {
        const err = error as { detail?: string };
        message.error(err.detail || 'Retry failed');
      },
    });
  };

  // --- Completed/Failed view with report ---
  if (isCompleted && report) {
    const failedColumns = [
      { title: 'Jira Key', dataIndex: 'jira_key', key: 'jira_key' },
      { title: 'Type', dataIndex: 'entity_type', key: 'entity_type' },
      { title: 'Error', dataIndex: 'error_message', key: 'error_message' },
    ];

    const skippedColumns = [
      { title: 'Jira Key', dataIndex: 'jira_key', key: 'jira_key' },
      { title: 'Type', dataIndex: 'entity_type', key: 'entity_type' },
      { title: 'Reason', dataIndex: 'skip_reason', key: 'skip_reason' },
    ];

    const summaryData = ENTITY_ORDER.map((et) => ({
      key: et,
      entityType: et,
      success: report.by_entity_type[et]?.success || 0,
      failed: report.by_entity_type[et]?.failed || 0,
      skipped: report.by_entity_type[et]?.skipped || 0,
      total: report.by_entity_type[et]?.total || 0,
    }));

    const summaryColumns = [
      { title: 'Entity Type', dataIndex: 'entityType', key: 'entityType' },
      { title: 'Success', dataIndex: 'success', key: 'success' },
      { title: 'Skipped', dataIndex: 'skipped', key: 'skipped' },
      { title: 'Failed', dataIndex: 'failed', key: 'failed' },
      { title: 'Total', dataIndex: 'total', key: 'total' },
    ];

    return (
      <div>
        <WizardSteps current={3} />

        <Card style={{ marginBottom: 24 }}>
          <Title level={3} style={{ textAlign: 'center', marginBottom: 8 }}>
            Migration {status.status === 'completed' ? 'Complete' : 'Finished with Errors'}
          </Title>
          <Text type="secondary" style={{ display: 'block', textAlign: 'center', marginBottom: 24 }}>
            {status.jira_project_key} → {status.rally_project_name}
          </Text>

          <HeroBar
            success={report.totals.success}
            skipped={report.totals.skipped}
            failed={report.totals.failed}
          />

          <Table
            dataSource={summaryData}
            columns={summaryColumns}
            pagination={false}
            size="middle"
            style={{ marginBottom: 24 }}
          />

          {report.failed_items.length > 0 && (
            <Card
              title={`Failed Items (${report.failed_items.length})`}
              type="inner"
              style={{ marginBottom: 16 }}
              extra={
                <Button
                  type="primary"
                  icon={<SyncOutlined />}
                  onClick={handleRetry}
                  loading={retryMutation.isPending}
                >
                  Retry Failed Items
                </Button>
              }
            >
              <Table<FailedItem>
                dataSource={report.failed_items}
                columns={failedColumns}
                pagination={false}
                size="small"
                rowKey="jira_key"
              />
            </Card>
          )}

          {report.skipped_items.length > 0 && (
            <Card title={`Skipped Items (${report.skipped_items.length})`} type="inner">
              <Table<SkippedItem>
                dataSource={report.skipped_items}
                columns={skippedColumns}
                pagination={false}
                size="small"
                rowKey="jira_key"
              />
            </Card>
          )}
        </Card>
      </div>
    );
  }

  // --- In-progress view ---
  return (
    <div>
      <WizardSteps current={3} />

      <Card>
        <Title level={3} style={{ textAlign: 'center', marginBottom: 8 }}>
          Migration In Progress
        </Title>
        <Text type="secondary" style={{ display: 'block', textAlign: 'center', marginBottom: 24 }}>
          {status.jira_project_key} → {status.rally_project_name}
        </Text>

        {/* Overall progress */}
        <div style={{ textAlign: 'center', marginBottom: 24 }}>
          <Progress
            type="circle"
            percent={overallPercent}
            strokeColor="#FF612B"
            size={120}
          />
          <div style={{ marginTop: 8 }}>
            <Text>
              {status.progress.overall.completed} / {status.progress.overall.total} items
            </Text>
          </div>
        </div>

        {/* Current item indicator */}
        {status.current_entity_type && status.current_item_key && (
          <div
            style={{
              textAlign: 'center',
              marginBottom: 24,
              padding: '8px 16px',
              background: '#f5f5f5',
              borderRadius: 6,
            }}
            role="status"
            aria-live="polite"
          >
            <SyncOutlined spin style={{ marginRight: 8, color: '#FF612B' }} />
            <Text>
              Migrating {status.current_entity_type} <strong>{status.current_item_key}</strong>...
            </Text>
          </div>
        )}

        {/* Per-entity progress */}
        <div>
          {ENTITY_ORDER.map((et) => {
            const prog = status.progress.by_entity_type[et];
            if (!prog) return null;
            return (
              <EntityProgress
                key={et}
                entityType={et}
                progress={prog}
                isActive={status.current_entity_type === et}
              />
            );
          })}
        </div>

        <div style={{ textAlign: 'center', marginTop: 16 }}>
          <Text type="secondary">
            You can safely close this page. The migration continues server-side.
          </Text>
        </div>
      </Card>
    </div>
  );
}
