import React, { useState, useEffect } from 'react';
import { Outlet, useNavigate, useLocation } from 'react-router-dom';
import { Layout as AntLayout, Menu, Button, Typography, Space, Avatar, Tooltip, Badge } from 'antd';
import {
  HomeOutlined,
  SearchOutlined,
  SwapOutlined,
  UserOutlined,
  LoginOutlined,
  LogoutOutlined,
  HeartOutlined,
  ShoppingCartOutlined,
  FileTextOutlined,
  PlusOutlined,
} from '@ant-design/icons';
import { isLoggedIn, removeToken } from '../utils/auth';
import { useUser } from '../contexts/UserContext';

const { Header, Content, Footer } = AntLayout;
const { Title } = Typography;

const AppLayout: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [loggedIn, setLoggedIn] = useState(isLoggedIn());
  const [cartCount, setCartCount] = useState(0);
  // 使用 UserContext 获取全局用户状态
  const { isAdmin, userInfo, refreshUser } = useUser();
  const nickname = userInfo?.nickname || '用户';

  useEffect(() => {
    setLoggedIn(isLoggedIn());
    updateCartCount();

    const handleCartUpdate = () => {
      updateCartCount();
    };
    window.addEventListener('cartUpdated', handleCartUpdate);
    return () => window.removeEventListener('cartUpdated', handleCartUpdate);
  }, [location.pathname]);

  const updateCartCount = () => {
    const cart = JSON.parse(localStorage.getItem('cart') || '[]');
    setCartCount(cart.length);
  };

  const menuItems = [
    {
      key: '/',
      icon: <HomeOutlined />,
      label: '首页',
      style: { fontSize: 14 },
    },
    {
      key: '/search',
      icon: <SearchOutlined />,
      label: '搜索',
      style: { fontSize: 14 },
    },
    {
      key: '/compare',
      icon: <SwapOutlined />,
      label: '对比',
      style: { fontSize: 14 },
    },
    ...(loggedIn
      ? isAdmin
        ? [
            // 管理员菜单：去掉购物车和我的订单，新增食品管理和订单管理
            {
              key: '/admin/foods',
              icon: <PlusOutlined />,
              label: '食品管理',
              style: { fontSize: 14 },
            },
            {
              key: '/admin/orders',
              icon: <FileTextOutlined />,
              label: '订单管理',
              style: { fontSize: 14 },
            },
            {
              key: '/profile',
              icon: <UserOutlined />,
              label: '个人中心',
              style: { fontSize: 14 },
            },
          ]
        : [
            // 普通用户菜单：购物车、订单、个人中心
            {
              key: '/cart',
              icon: <Badge count={cartCount} showZero={false}><ShoppingCartOutlined /></Badge>,
              label: '购物车',
              style: { fontSize: 14 },
            },
            {
              key: '/orders',
              icon: <FileTextOutlined />,
              label: '订单',
              style: { fontSize: 14 },
            },
            {
              key: '/profile',
              icon: <UserOutlined />,
              label: '个人中心',
              style: { fontSize: 14 },
            },
          ]
      : []),
  ];

  const selectedKey =
    menuItems.find(
      (item) =>
        location.pathname.startsWith(item.key) && item.key !== '/'
          ? true
          : location.pathname === item.key
    )?.key || '/';

  const handleLogout = () => {
    removeToken();
    setLoggedIn(false);
    // 刷新用户状态，清除 UserContext 中的数据
    refreshUser();
    navigate('/login');
  };

  return (
    <AntLayout style={{ minHeight: '100vh', background: '#f5f7fa' }}>
      <Header
        style={{
          display: 'flex',
          alignItems: 'center',
          background: '#fff',
          boxShadow: '0 2px 20px rgba(0,0,0,0.06)',
          padding: '0 32px',
          position: 'sticky',
          top: 0,
          zIndex: 100,
          height: 64,
        }}
      >
        {/* Logo */}
        <div
          style={{
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            marginRight: 60,
            gap: 10,
          }}
          onClick={() => navigate('/')}
        >
          <div
            style={{
              width: 40,
              height: 40,
              background: 'linear-gradient(135deg, #52c41a 0%, #389e0d 100%)',
              borderRadius: 12,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: 20,
              boxShadow: '0 4px 12px rgba(82,196,26,0.3)',
            }}
          >
            🍎
          </div>
          <Title level={4} style={{ margin: 0, color: '#1f1f1f', fontWeight: 600 }}>
            食品智选
          </Title>
        </div>

        {/* 导航菜单 */}
        <Menu
          mode="horizontal"
          selectedKeys={[selectedKey]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
          style={{
            flex: 1,
            border: 'none',
          }}
          theme="light"
        />

        {/* 用户操作 */}
        <Space size="middle">
          {loggedIn ? (
            <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
              <span style={{ fontSize: 14, color: '#333', fontWeight: 500 }}>
                {nickname}
              </span>
              <Tooltip title="个人中心">
                <Avatar
                  icon={<UserOutlined />}
                  size={36}
                  style={{
                    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                    cursor: 'pointer',
                  }}
                  onClick={() => navigate('/profile')}
                />
              </Tooltip>
              <Tooltip title="退出登录">
                <Button
                  type="text"
                  icon={<LogoutOutlined />}
                  onClick={handleLogout}
                  style={{
                    fontSize: 14,
                    color: '#666',
                    padding: '0 16px',
                  }}
                >
                  退出
                </Button>
              </Tooltip>
            </div>
          ) : (
            <>
              <Button
                type="text"
                onClick={() => navigate('/login')}
                style={{
                  fontSize: 14,
                  color: '#666',
                  padding: '0 16px',
                }}
              >
                登录
              </Button>
              <Button
                type="primary"
                icon={<LoginOutlined />}
                onClick={() => navigate('/register')}
                style={{
                  borderRadius: 8,
                  height: 36,
                  fontSize: 14,
                  background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                  border: 'none',
                  boxShadow: '0 4px 12px rgba(102,126,234,0.3)',
                }}
              >
                注册
              </Button>
            </>
          )}
        </Space>
      </Header>

      <Content style={{ flex: 1, padding: '32px 24px' }}>
        <div
          style={{
            maxWidth: 1280,
            margin: '0 auto',
            width: '100%',
          }}
        >
          <Outlet />
        </div>
      </Content>

      <Footer
        style={{
          textAlign: 'center',
          background: '#fff',
          color: '#999',
          boxShadow: '0 -2px 10px rgba(0,0,0,0.04)',
          padding: '24px 0',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8 }}>
          <HeartOutlined style={{ color: '#ff4d4f', fontSize: 14 }} />
          <span>食品成分智能筛选与导购平台 ©{new Date().getFullYear()}</span>
        </div>
        <Typography.Text type="secondary" style={{ fontSize: 12 }}>
          基于RAG向量检索与大模型
        </Typography.Text>
      </Footer>
    </AntLayout>
  );
};

export default AppLayout;
