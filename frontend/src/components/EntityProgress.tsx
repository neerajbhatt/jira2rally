import { Progress, Typography } from 'antd';
import { CheckCircleFilled } from '@ant-design/icons';
import type { EntityProgress as EntityProgressType } from '../types/api';

const { Text } = Typography;

interface EntityProgressProps {
  entityType: string;
  progress: EntityProgressType;
  isActive: boolean;
}

const ENTITY_LABELS: Record<string, string> = {
  Iteration: 'Iterations',
  Feature: 'Features (Epics)',
  UserStory: 'User Stories',
  Defect: 'Defects (Bugs)',
  Task: 'Tasks',
};

export default function EntityProgress({ entityType, progress, isActive }: EntityProgressProps) {
  const { completed, total, failed, skipped } = progress;
  const percent = total > 0 ? Math.round((completed / total) * 100) : 0;
  const isDone = total > 0 && completed === total;
  const label = ENTITY_LABELS[entityType] || entityType;

  return (
    <div
      style={{
        padding: '8px 16px',
        background: isActive ? '#fff7e6' : 'transparent',
        borderRadius: 6,
        border: isActive ? '1px solid #ffd591' : '1px solid transparent',
        marginBottom: 8,
      }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Text strong={isActive}>
          {isDone && <CheckCircleFilled style={{ color: '#52c41a', marginRight: 8 }} />}
          {label}
        </Text>
        <Text type="secondary">
          {completed}/{total}
          {failed > 0 && <span style={{ color: '#ff4d4f', marginLeft: 8 }}>{failed} failed</span>}
          {skipped > 0 && <span style={{ color: '#faad14', marginLeft: 8 }}>{skipped} skipped</span>}
        </Text>
      </div>
      <Progress
        percent={percent}
        size="small"
        showInfo={false}
        strokeColor={isDone ? '#52c41a' : '#FF612B'}
        status={isActive ? 'active' : 'normal'}
      />
    </div>
  );
}
