import { Steps } from 'antd';

const steps = [
  { title: 'Authenticate' },
  { title: 'Select Projects' },
  { title: 'Preview' },
  { title: 'Migrate' },
];

interface WizardStepsProps {
  current: number;
}

export default function WizardSteps({ current }: WizardStepsProps) {
  return (
    <Steps
      current={current}
      items={steps}
      style={{ marginBottom: 32 }}
    />
  );
}
