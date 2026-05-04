import { Button, Card, Form, Input, message, Typography } from 'antd';
import { CheckCircleFilled, CloseCircleFilled } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import WizardSteps from '../components/WizardSteps';
import { useAppContext } from '../context/AppContext';
import { useValidateTokens } from '../hooks/useAuth';

const { Title, Text } = Typography;

export default function AuthPage() {
  const [form] = Form.useForm();
  const navigate = useNavigate();
  const { setAuthenticated } = useAppContext();
  const validateMutation = useValidateTokens();

  const onFinish = (values: { jira_email: string; jira_token: string; rally_api_key: string }) => {
    validateMutation.mutate(values, {
      onSuccess: (data) => {
        if (data.session_created) {
          setAuthenticated(
            data.jira.display_name || values.jira_email,
            data.rally.display_name || 'Rally User',
          );
          message.success('Authentication successful');
          navigate('/projects');
        }
      },
      onError: (error: unknown) => {
        const err = error as { detail?: string };
        message.error(err.detail || 'Authentication failed');
      },
    });
  };

  const jiraResult = validateMutation.data?.jira;
  const rallyResult = validateMutation.data?.rally;

  return (
    <div>
      <WizardSteps current={0} />
      <Card style={{ maxWidth: 520, margin: '0 auto' }}>
        <Title level={3} style={{ textAlign: 'center', marginBottom: 8 }}>
          Connect Your Accounts
        </Title>
        <Text type="secondary" style={{ display: 'block', textAlign: 'center', marginBottom: 24 }}>
          Enter your Jira and Rally credentials to begin migration
        </Text>

        <Form form={form} layout="vertical" onFinish={onFinish} autoComplete="off">
          <Form.Item
            label="Jira Email"
            name="jira_email"
            rules={[{ required: true, type: 'email', message: 'Enter a valid email' }]}
          >
            <Input placeholder="you@company.com" size="large" />
          </Form.Item>

          <Form.Item
            label="Jira API Token"
            name="jira_token"
            rules={[{ required: true, message: 'Jira API token is required' }]}
            help={
              jiraResult
                ? jiraResult.valid
                  ? <Text type="success"><CheckCircleFilled /> Jira connected</Text>
                  : <Text type="danger"><CloseCircleFilled /> {jiraResult.error}</Text>
                : undefined
            }
          >
            <Input.Password placeholder="Paste your Jira API token" size="large" />
          </Form.Item>

          <Form.Item
            label="Rally API Key"
            name="rally_api_key"
            rules={[{ required: true, message: 'Rally API key is required' }]}
            help={
              rallyResult
                ? rallyResult.valid
                  ? <Text type="success"><CheckCircleFilled /> Rally connected</Text>
                  : <Text type="danger"><CloseCircleFilled /> {rallyResult.error}</Text>
                : undefined
            }
          >
            <Input.Password placeholder="Paste your Rally API key" size="large" />
          </Form.Item>

          <Form.Item>
            <Button
              type="primary"
              htmlType="submit"
              block
              size="large"
              loading={validateMutation.isPending}
            >
              Validate & Connect
            </Button>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
}
