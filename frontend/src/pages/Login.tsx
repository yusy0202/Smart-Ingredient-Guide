import React, { useState } from 'react';
import { Form, Input, Button, Card, Typography, message } from 'antd';
import { UserOutlined, LockOutlined } from '@ant-design/icons';
import { useNavigate, Link } from 'react-router-dom';
import { login } from '../api';
import { saveToken } from '../utils/auth';
import { useUser } from '../contexts/UserContext';

const { Title, Text } = Typography;

const Login: React.FC = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const { refreshUser } = useUser();

  const handleSubmit = async (values: { account: string; password: string }) => {
    setLoading(true);
    try {
      const res: any = await login(values);
      // 兼容多种返回格式
      const accessToken =
        res?.data?.access_token ||
        res?.access_token ||
        (res?.data?.data?.access_token);
      if (accessToken) {
        saveToken(accessToken);
        message.success('登录成功');
        // 刷新用户状态
        await refreshUser();
        navigate('/', { replace: true });
      } else {
        message.error('登录响应异常，请重试');
      }
    } catch (err: any) {
      // 如果是因为后台返回 401 导致的异常，错误消息已由拦截器显示
      const msg = err?.response?.data?.detail || err?.message || '登录失败，请检查账号和密码';
      // 避免重复显示与拦截器相同的消息
      if (msg.indexOf('登录已过期') === -1) {
        message.error(msg);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      style={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      }}
    >
      <Card
        style={{
          width: 400,
          borderRadius: 12,
          boxShadow: '0 8px 24px rgba(0,0,0,0.15)',
        }}
      >
        <div style={{ textAlign: 'center', marginBottom: 24 }}>
          <Title level={3} style={{ marginBottom: 4 }}>
            食品智选
          </Title>
          <Text type="secondary">登录你的账户</Text>
        </div>

        <Form onFinish={handleSubmit} size="large">
          <Form.Item
            name="account"
            rules={[{ required: true, message: '请输入手机号/邮箱' }]}
          >
            <Input
              prefix={<UserOutlined />}
              placeholder="手机号/邮箱"
            />
          </Form.Item>
          <Form.Item
            name="password"
            rules={[{ required: true, message: '请输入密码' }]}
          >
            <Input.Password
              prefix={<LockOutlined />}
              placeholder="密码"
            />
          </Form.Item>
          <Form.Item>
            <Button
              type="primary"
              htmlType="submit"
              loading={loading}
              block
              style={{ borderRadius: 6 }}
            >
              登录
            </Button>
          </Form.Item>
        </Form>

        <div style={{ textAlign: 'center' }}>
          <Text type="secondary">
            还没有账户？{' '}
            <Link to="/register">立即注册</Link>
          </Text>
        </div>
      </Card>
    </div>
  );
};

export default Login;
