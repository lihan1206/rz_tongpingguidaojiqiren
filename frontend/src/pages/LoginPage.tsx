import { Button, Card, Form, Input, message } from 'antd';
import { LockOutlined, UserOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { api } from '../services/api';
import { saveSession } from '../store/auth';
import { baseSchemas, zodRule } from '../utils/validators';

type LoginValues = {
  username: string;
  password: string;
};

type LoginPageProps = {
  onLoginSuccess: () => void;
};

function LoginPage({ onLoginSuccess }: LoginPageProps) {
  const navigate = useNavigate();

  const onFinish = async (values: LoginValues) => {
    try {
      const { data } = await api.post('/auth/login', values);
      saveSession(data.token, {
        username: data.username,
        displayName: data.display_name
      });
      onLoginSuccess();
      message.success('登录成功');
      navigate('/');
    } catch (error: any) {
      message.error(error.response?.data?.detail ?? '登录失败，请稍后重试');
    }
  };

  return (
    <main className="login-shell">
      <section className="login-panel">
        <div className="login-glow" />
        <Card className="login-card" bordered={false}>
          <h1 className="login-title">瞳骋轨道机器人远程诊断与维护管理系统</h1>
          <Form layout="vertical" onFinish={onFinish} size="large">
            <Form.Item
              label="账号"
              name="username"
              rules={[zodRule(baseSchemas.shortText, '请输入账号')]}
            >
              <Input prefix={<UserOutlined />} placeholder="请输入账号" />
            </Form.Item>
            <Form.Item
              label="密码"
              name="password"
              rules={[zodRule(baseSchemas.password, '请输入密码')]}
            >
              <Input.Password prefix={<LockOutlined />} placeholder="请输入密码" />
            </Form.Item>
            <Button type="primary" htmlType="submit" block className="primary-btn">
              进入系统
            </Button>
          </Form>
        </Card>
      </section>
    </main>
  );
}

export default LoginPage;
