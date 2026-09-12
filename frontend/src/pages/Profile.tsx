import React, { useState, useEffect } from 'react';
import {
  Card,
  Form,
  Input,
  Button,
  Tabs,
  InputNumber,
  Select,
  Checkbox,
  Typography,
  message,
  List,
  Tag,
  Spin,
  Table,
  Popconfirm,
  Switch,
} from 'antd';
import {
  UserOutlined,
  HeartOutlined,
  HistoryOutlined,
  TeamOutlined,
  EditOutlined,
  DeleteOutlined,
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import request from '../utils/request';
import { isLoggedIn } from '../utils/auth';

const { Title, Text } = Typography;
const { Option } = Select;
const { TextArea } = Input;

const allergenOptions = [
  '花生', '牛奶', '鸡蛋', '大豆', '小麦', '坚果', '鱼类', '甲壳类',
];

const dietOptions = [
  '均衡饮食', '素食', '纯素', '低碳水', '生酮', '地中海饮食', '无麸质',
];

interface UserItem {
  id: number;
  phone?: string;
  email?: string;
  nickname?: string;
  is_active: boolean;
  is_admin: boolean;
  created_at?: string;
}

const Profile: React.FC = () => {
  const navigate = useNavigate();
  const [profileForm] = Form.useForm();
  const [healthForm] = Form.useForm();
  const [profileLoading, setProfileLoading] = useState(false);
  const [healthLoading, setHealthLoading] = useState(false);
  const [saveLoading, setSaveLoading] = useState(false);
  const [searchHistory, setSearchHistory] = useState<any[]>([]);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [isAdmin, setIsAdmin] = useState(false);
  const [users, setUsers] = useState<UserItem[]>([]);
  const [usersLoading, setUsersLoading] = useState(false);
  const [activeTab, setActiveTab] = useState<string>('profile');

  useEffect(() => {
    if (!isLoggedIn()) {
      message.warning('请先登录');
      navigate('/login');
      return;
    }
    loadProfile();
    loadSearchHistory();
  }, []);

  useEffect(() => {
    if (activeTab === 'users' && isAdmin) {
      loadUsers();
    }
  }, [activeTab, isAdmin]);

  const loadProfile = async () => {
    setProfileLoading(true);
    try {
      const res: any = await request.get('/users/profile');
      const data = res.data || res;
      profileForm.setFieldsValue({
        nickname: data.nickname,
        email: data.email,
        phone: data.phone,
      });
      setIsAdmin(data.is_admin || false);
      // 只有非管理员才加载健康档案
      if (!data.is_admin) {
        loadHealthProfile();
      }
    } catch {
      // ignore
    } finally {
      setProfileLoading(false);
    }
  };

  const loadHealthProfile = async () => {
    setHealthLoading(true);
    try {
      const res: any = await request.get('/users/health-profile');
      const data = res.data || res;
      healthForm.setFieldsValue({
        height: data.height,
        weight: data.weight,
        diet_preference: data.diet_preference,
        allergies: data.allergies || [],
        aversions: data.aversions?.join(', ') || '',
      });
    } catch {
      // ignore
    } finally {
      setHealthLoading(false);
    }
  };

  const loadSearchHistory = async () => {
    setHistoryLoading(true);
    try {
      const res: any = await request.get('/users/search-history');
      setSearchHistory(res.data || []);
    } catch {
      // ignore
    } finally {
      setHistoryLoading(false);
    }
  };

  const loadUsers = async () => {
    setUsersLoading(true);
    try {
      const res: any = await request.get('/users/list');
      setUsers(res.data || []);
    } catch {
      message.error('获取用户列表失败');
    } finally {
      setUsersLoading(false);
    }
  };

  const handleSaveProfile = async () => {
    try {
      const values = await profileForm.validateFields();
      setSaveLoading(true);
      await request.put('/users/profile', values);
      message.success('个人信息已保存');
    } catch {
      // validation error
    } finally {
      setSaveLoading(false);
    }
  };

  const handleSaveHealth = async () => {
    try {
      const values = await healthForm.validateFields();
      setSaveLoading(true);
      const data: any = {
        ...values,
        aversions: values.aversions
          ? values.aversions.split(/[,，]/).map((s: string) => s.trim()).filter(Boolean)
          : (values.aversions || []),
      };
      await request.put('/users/health-profile', data);
      message.success('健康档案已保存');
    } catch {
      // validation error
    } finally {
      setSaveLoading(false);
    }
  };

  const handleToggleUserStatus = async (userId: number, currentStatus: boolean) => {
    try {
      const res: any = await request.put(`/users/${userId}/status`);
      if (res.code === 200) {
        message.success(currentStatus ? '用户已禁用' : '用户已启用');
        loadUsers();
      } else {
        message.error(res.message || '操作失败');
      }
    } catch {
      message.error('操作失败');
    }
  };

  const handleToggleAdmin = async (userId: number, currentAdmin: boolean) => {
    try {
      const res: any = await request.put(`/users/${userId}/admin`, null, {
        params: { is_admin: !currentAdmin },
      });
      if (res.code === 200) {
        message.success(currentAdmin ? '已取消管理员权限' : '已设置为管理员');
        loadUsers();
      } else {
        message.error(res.message || '操作失败');
      }
    } catch {
      message.error('操作失败');
    }
  };

  const handleDeleteUser = async (userId: number) => {
    try {
      const res: any = await request.delete(`/users/${userId}`);
      if (res.code === 200) {
        message.success('删除成功');
        loadUsers();
      } else {
        message.error(res.message || '删除失败');
      }
    } catch {
      message.error('操作失败');
    }
  };

  const userColumns = [
    {
      title: 'ID',
      dataIndex: 'id',
      key: 'id',
      width: 60,
    },
    {
      title: '昵称',
      dataIndex: 'nickname',
      key: 'nickname',
    },
    {
      title: '手机号',
      dataIndex: 'phone',
      key: 'phone',
    },
    {
      title: '邮箱',
      dataIndex: 'email',
      key: 'email',
    },
    {
      title: '角色',
      dataIndex: 'is_admin',
      key: 'is_admin',
      render: (admin: boolean) => (
        <Tag color={admin ? 'red' : 'blue'}>{admin ? '管理员' : '普通用户'}</Tag>
      ),
    },
    {
      title: '状态',
      dataIndex: 'is_active',
      key: 'is_active',
      render: (active: boolean, record: UserItem) => (
        <Switch
          checked={active}
          onChange={() => handleToggleUserStatus(record.id, active)}
        />
      ),
    },
    {
      title: '操作',
      key: 'action',
      render: (_: unknown, record: UserItem) => (
        <div style={{ display: 'flex', gap: 8 }}>
          <Button
            type="text"
            icon={<EditOutlined />}
            onClick={() => handleToggleAdmin(record.id, record.is_admin)}
          >
            {record.is_admin ? '取消管理员' : '设为管理员'}
          </Button>
          <Popconfirm
            title="确定要删除这个用户吗？"
            onConfirm={() => handleDeleteUser(record.id)}
            okText="确定"
            cancelText="取消"
          >
            <Button type="text" danger icon={<DeleteOutlined />}>
              删除
            </Button>
          </Popconfirm>
        </div>
      ),
    },
  ];

  // 基础Tab：个人信息和搜索历史
  const baseTabItems = [
    {
      key: 'profile',
      label: (
        <span>
          <UserOutlined /> 个人信息
        </span>
      ),
      children: (
        <Spin spinning={profileLoading}>
          <Form
            form={profileForm}
            layout="vertical"
            style={{ maxWidth: 500 }}
          >
            <Form.Item label="昵称" name="nickname">
              <Input prefix={<UserOutlined />} />
            </Form.Item>
            <Form.Item
              label="邮箱"
              name="email"
              rules={[
                { type: 'email', message: '请输入有效的邮箱地址' },
              ]}
            >
              <Input placeholder="请输入邮箱" />
            </Form.Item>
            <Form.Item label="手机号" name="phone">
              <Input placeholder="请输入手机号" />
            </Form.Item>
            <Form.Item>
              <Button type="primary" onClick={handleSaveProfile} loading={saveLoading}>
                保存修改
              </Button>
            </Form.Item>
          </Form>
        </Spin>
      ),
    },
    {
      key: 'history',
      label: (
        <span>
          <HistoryOutlined /> 搜索历史
        </span>
      ),
      children: (
        <Spin spinning={historyLoading}>
          {searchHistory.length > 0 ? (
            <List
              dataSource={searchHistory}
              renderItem={(item: any) => (
                <List.Item
                  actions={[
                    <Button
                      type="link"
                      onClick={() => navigate(`/search?q=${encodeURIComponent(item.query || item.keyword)}`)}
                    >
                      再次搜索
                    </Button>,
                  ]}
                >
                  <List.Item.Meta
                    title={item.query || item.keyword}
                    description={item.created_at || item.time}
                  />
                </List.Item>
              )}
            />
          ) : (
            <div style={{ textAlign: 'center', padding: 40 }}>
              <Text type="secondary">暂无搜索历史</Text>
            </div>
          )}
        </Spin>
      ),
    },
  ];

  // 管理员Tab：员工管理
  const adminTabItems = [
    {
      key: 'users',
      label: (
        <span>
          <TeamOutlined /> 员工管理
        </span>
      ),
      children: (
        <Spin spinning={usersLoading}>
          <div style={{ marginBottom: 16 }}>
            <Button onClick={loadUsers}>刷新列表</Button>
          </div>
          <Table
            dataSource={users}
            columns={userColumns}
            rowKey="id"
            pagination={{ pageSize: 10 }}
          />
        </Spin>
      ),
    },
  ];

  // 普通用户Tab：健康档案
  const userTabItems = [
    {
      key: 'health',
      label: (
        <span>
          <HeartOutlined /> 健康档案
        </span>
      ),
      children: (
        <Spin spinning={healthLoading}>
          <Form
            form={healthForm}
            layout="vertical"
            style={{ maxWidth: 500 }}
          >
            <Form.Item label="身高 (cm)" name="height">
              <InputNumber min={50} max={250} style={{ width: '100%' }} placeholder="请输入身高" />
            </Form.Item>
            <Form.Item label="体重 (kg)" name="weight">
              <InputNumber min={20} max={300} style={{ width: '100%' }} placeholder="请输入体重" />
            </Form.Item>
            <Form.Item label="饮食偏好" name="diet_preference">
              <Select placeholder="请选择饮食偏好" allowClear>
                {dietOptions.map((d) => (
                  <Option key={d} value={d}>{d}</Option>
                ))}
              </Select>
            </Form.Item>
            <Form.Item label="过敏原" name="allergies">
              <Checkbox.Group options={allergenOptions.map((a) => ({ label: a, value: a }))} />
            </Form.Item>
            <Form.Item
              label="忌口食材（逗号分隔）"
              name="aversions"
            >
              <TextArea rows={2} placeholder="如：香菜、芹菜、茴香" />
            </Form.Item>
            <Form.Item>
              <Button type="primary" onClick={handleSaveHealth} loading={saveLoading}>
                保存健康档案
              </Button>
            </Form.Item>
          </Form>
        </Spin>
      ),
    },
  ];

  // 根据角色组合Tab
  const tabItems = isAdmin
    ? [...baseTabItems, ...adminTabItems]
    : [...baseTabItems, ...userTabItems];

  return (
    <div>
      <Title level={3}>个人中心</Title>
      <Card>
        <Tabs
          activeKey={activeTab}
          onChange={(key) => setActiveTab(key)}
          items={tabItems}
        />
      </Card>
    </div>
  );
};

export default Profile;
