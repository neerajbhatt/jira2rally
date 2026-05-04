import { Tooltip, Typography } from 'antd';

const { Text } = Typography;

interface HeroBarProps {
  success: number;
  skipped: number;
  failed: number;
}

export default function HeroBar({ success, skipped, failed }: HeroBarProps) {
  const total = success + skipped + failed;
  if (total === 0) return null;

  const successPct = (success / total) * 100;
  const skippedPct = (skipped / total) * 100;
  const failedPct = (failed / total) * 100;

  return (
    <div style={{ marginBottom: 24 }}>
      <div
        style={{
          display: 'flex',
          height: 32,
          borderRadius: 6,
          overflow: 'hidden',
          border: '1px solid #E0E0E0',
        }}
      >
        {successPct > 0 && (
          <Tooltip title={`Success: ${success}`}>
            <div
              style={{
                width: `${successPct}%`,
                background: '#52c41a',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: '#fff',
                fontSize: 12,
                fontWeight: 600,
              }}
            >
              {successPct > 8 ? success : ''}
            </div>
          </Tooltip>
        )}
        {skippedPct > 0 && (
          <Tooltip title={`Skipped: ${skipped}`}>
            <div
              style={{
                width: `${skippedPct}%`,
                background: '#faad14',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: '#fff',
                fontSize: 12,
                fontWeight: 600,
              }}
            >
              {skippedPct > 8 ? skipped : ''}
            </div>
          </Tooltip>
        )}
        {failedPct > 0 && (
          <Tooltip title={`Failed: ${failed}`}>
            <div
              style={{
                width: `${failedPct}%`,
                background: '#ff4d4f',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: '#fff',
                fontSize: 12,
                fontWeight: 600,
              }}
            >
              {failedPct > 8 ? failed : ''}
            </div>
          </Tooltip>
        )}
      </div>
      <div style={{ display: 'flex', gap: 24, marginTop: 8 }}>
        <Text>
          <span style={{ color: '#52c41a', fontWeight: 600 }}>&#9632;</span> Success: {success}
        </Text>
        <Text>
          <span style={{ color: '#faad14', fontWeight: 600 }}>&#9632;</span> Skipped: {skipped}
        </Text>
        <Text>
          <span style={{ color: '#ff4d4f', fontWeight: 600 }}>&#9632;</span> Failed: {failed}
        </Text>
        <Text type="secondary">Total: {total}</Text>
      </div>
    </div>
  );
}
