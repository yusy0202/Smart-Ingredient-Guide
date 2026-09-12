import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Card, Button, Select, message, Tag, Spin, Collapse, Modal, Table } from 'antd';
import { ShoppingCartOutlined, FileTextOutlined, ClockCircleOutlined, CheckCircleOutlined, CloseCircleOutlined, TruckOutlined } from '@ant-design/icons';
import { getOrders, getProfile } from '../api';
import { getStableImageUrl } from '../utils/foodCategoryMap';
import request from '../utils/request';

interface OrderItem {
  id: number;
  order_id: number;
  food_id: number;
  food_name: string;
  food_brand: string;
  quantity: number;
  unit_price: number;
}

interface Order {
  id: number;
  order_no: string;
  user_id: number;
  total_price: number;
  status: string;
  receiver_name: string;
  receiver_phone: string;
  receiver_address: string;
  remark: string;
  items: OrderItem[];
  created_at: string;
}

const Orders: React.FC = () => {
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(false);
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [isAdmin, setIsAdmin] = useState(false);
  const [expandedRowKeys, setExpandedRowKeys] = useState<React.Key[]>([]);
  const navigate = useNavigate();

  const statusMap: Record<string, { label: string; color: string; icon: React.ReactNode }> = {
    pending: { label: '待支付', color: 'orange', icon: <ClockCircleOutlined /> },
    paid: { label: '已支付', color: 'blue', icon: <CheckCircleOutlined /> },
    shipped: { label: '已发货', color: 'cyan', icon: <TruckOutlined /> },
    completed: { label: '已完成', color: 'green', icon: <FileTextOutlined /> },
    cancelled: { label: '已取消', color: 'red', icon: <CloseCircleOutlined /> },
  };

  useEffect(() => {
    loadOrders();
    loadUserRole();
  }, [statusFilter]);

  const loadUserRole = async () => {
    try {
      const res: any = await getProfile();
      const data = res.data || res;
      setIsAdmin(data.is_admin || false);
    } catch {
      setIsAdmin(false);
    }
  };

  const loadOrders = async () => {
    setLoading(true);
    try {
      const params = statusFilter === 'all' ? undefined : { status: statusFilter };
      const res: any = await getOrders(params);
      setOrders(res.data || []);
    } catch (error) {
      message.error('获取订单失败');
    } finally {
      setLoading(false);
    }
  };

  const handleUpdateStatus = async (orderId: number, status: string, statusLabel: string) => {
    try {
      const res: any = await request.put(`/orders/${orderId}/status`, null, { params: { status } });
      if (res.code === 200) {
        message.success(`订单已${statusLabel}`);
        loadOrders();
      } else {
        message.error(res.message || '操作失败');
      }
    } catch (error: any) {
      message.error(error.response?.data?.message || '操作失败');
    }
  };

  const handlePayOrder = (orderId: number) => {
    Modal.confirm({
      title: '确认支付',
      content: '确定要支付此订单吗？',
      okText: '确认支付',
      cancelText: '取消',
      onOk: () => {
        handleUpdateStatus(orderId, 'paid', '支付成功');
      },
    });
  };

  const handleCancelOrder = (orderId: number) => {
    Modal.confirm({
      title: '取消订单',
      content: '确定要取消此订单吗？',
      okText: '确认取消',
      cancelText: '取消',
      onOk: () => {
        handleUpdateStatus(orderId, 'cancelled', '已取消');
      },
    });
  };

  const columns = [
    {
      title: '订单编号',
      dataIndex: 'order_no',
      key: 'order_no',
      ellipsis: true,
      render: (text: string, record: Order) => (
        <span
          style={{ color: '#1890ff', cursor: 'pointer', textDecoration: 'none' }}
          onClick={(e) => {
            e.stopPropagation();
            const isExpanded = expandedRowKeys.includes(record.id);
            if (isExpanded) {
              setExpandedRowKeys(expandedRowKeys.filter(key => key !== record.id));
            } else {
              setExpandedRowKeys([...expandedRowKeys, record.id]);
            }
          }}
        >
          {text}
        </span>
      ),
    },
    {
      title: '商品',
      dataIndex: 'items',
      key: 'items',
      render: (items: OrderItem[]) => (
        <div>
          {items.map(item => (
            <div key={item.id} style={{ marginBottom: 4 }}>
              {item.food_name} x {item.quantity}
            </div>
          ))}
        </div>
      ),
    },
    {
      title: '收货人',
      dataIndex: 'receiver_name',
      key: 'receiver_name',
    },
    {
      title: '金额',
      dataIndex: 'total_price',
      key: 'total_price',
      render: (price: number) => `${price.toFixed(2)} 元`,
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => {
        const statusInfo = statusMap[status] || { label: status, color: 'default', icon: null };
        return (
          <Tag color={statusInfo.color} icon={statusInfo.icon}>
            {statusInfo.label}
          </Tag>
        );
      },
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (time: string) => time ? new Date(time).toLocaleString() : '-',
    },
    {
      title: '操作',
      key: 'action',
      render: (_: unknown, record: Order) => {
        const actions: React.ReactNode[] = [];

        // 普通用户操作：待支付订单可以支付或取消
        if (!isAdmin) {
          if (record.status === 'pending') {
            actions.push(
              <Button
                key="pay"
                type="primary"
                size="small"
                onClick={() => handlePayOrder(record.id)}
                style={{ marginRight: 8 }}
              >
                立即支付
              </Button>
            );
            actions.push(
              <Button
                key="cancel"
                type="text"
                danger
                size="small"
                onClick={() => handleCancelOrder(record.id)}
              >
                取消订单
              </Button>
            );
          }
          return actions;
        }

        // 管理员操作：可以进行所有状态流转
        if (record.status === 'pending') {
          actions.push(
            <Button
              key="pay"
              type="primary"
              size="small"
              onClick={() => handleUpdateStatus(record.id, 'paid', '支付成功')}
              style={{ marginRight: 8 }}
            >
              确认支付
            </Button>
          );
          actions.push(
            <Button
              key="cancel"
              type="text"
              danger
              size="small"
              onClick={() => handleUpdateStatus(record.id, 'cancelled', '已取消')}
            >
              取消订单
            </Button>
          );
        } else if (record.status === 'paid') {
          actions.push(
            <Button
              key="ship"
              type="primary"
              size="small"
              onClick={() => handleUpdateStatus(record.id, 'shipped', '已发货')}
              style={{ marginRight: 8 }}
            >
              确认发货
            </Button>
          );
          actions.push(
            <Button
              key="cancel"
              type="text"
              danger
              size="small"
              onClick={() => handleUpdateStatus(record.id, 'cancelled', '已取消')}
            >
              取消订单
            </Button>
          );
        } else if (record.status === 'shipped') {
          actions.push(
            <Button
              key="complete"
              type="primary"
              size="small"
              onClick={() => handleUpdateStatus(record.id, 'completed', '已完成')}
            >
              确认完成
            </Button>
          );
        }

        return actions.length > 0 ? actions : null;
      },
    },
  ];

  return (
    <div style={{ padding: '24px', maxWidth: 1200, margin: '0 auto' }}>
      {/* 页面标题 */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 24 }}>
        <FileTextOutlined style={{ fontSize: 32, color: '#1890ff' }} />
        <div>
          <h1 style={{ fontSize: 24, fontWeight: 600, margin: 0 }}>我的订单</h1>
          <p style={{ color: '#999', margin: '4px 0 0' }}>共 {orders.length} 个订单</p>
        </div>
      </div>

      {/* 筛选栏 */}
      <div style={{ marginBottom: 24, display: 'flex', gap: 12 }}>
        <Select
          value={statusFilter}
          onChange={setStatusFilter}
          style={{ width: 160 }}
          options={[
            { value: 'all', label: '全部订单' },
            { value: 'pending', label: '待支付' },
            { value: 'paid', label: '已支付' },
            { value: 'shipped', label: '已发货' },
            { value: 'completed', label: '已完成' },
            { value: 'cancelled', label: '已取消' },
          ]}
        />
        <Button onClick={loadOrders}>刷新</Button>
      </div>

      {/* 订单列表 */}
      {orders.length === 0 ? (
        <Card style={{ textAlign: 'center', padding: 60 }}>
          <ShoppingCartOutlined style={{ fontSize: 64, color: '#d9d9d9', marginBottom: 16 }} />
          <p style={{ fontSize: 16, color: '#999' }}>暂无订单</p>
          <Button
            type="primary"
            style={{ marginTop: 16 }}
            onClick={() => navigate('/')}
          >
            去购物
          </Button>
        </Card>
      ) : (
        <Table
          dataSource={orders}
          columns={columns}
          rowKey="id"
          loading={loading}
          pagination={{ pageSize: 10 }}
          expandable={{
            expandedRowKeys,
            onExpand: (expanded, record) => {
              setExpandedRowKeys(expanded ? [...expandedRowKeys, record.id] : expandedRowKeys.filter(key => key !== record.id));
            },
            expandedRowRender: (record: Order) => (
              <Card size="small" title="订单详情">
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
                  <div>
                    <p><strong>收货人：</strong>{record.receiver_name}</p>
                    <p><strong>手机号：</strong>{record.receiver_phone}</p>
                    <p><strong>地址：</strong>{record.receiver_address}</p>
                    {record.remark && (
                      <p><strong>备注：</strong>{record.remark}</p>
                    )}
                  </div>
                  <div>
                    <p><strong>商品清单：</strong></p>
                    <div style={{ maxHeight: 200, overflowY: 'auto' }}>
                      {record.items.map(item => (
                        <div key={item.id} style={{ display: 'flex', gap: 12, padding: 8, borderBottom: '1px solid #f0f0f0' }}>
                          <img
                            src={getStableImageUrl(item.food_name, item.food_brand)}
                            alt={item.food_name}
                            style={{ width: 60, height: 60, objectFit: 'cover', borderRadius: 8 }}
                          />
                          <div>
                            <p style={{ margin: 0, fontWeight: 500 }}>{item.food_name}</p>
                            <p style={{ margin: 4, color: '#999', fontSize: 12 }}>{item.food_brand}</p>
                            <p style={{ margin: 0, fontSize: 14 }}>
                              {item.unit_price.toFixed(2)} x {item.quantity} = {(item.unit_price * item.quantity).toFixed(2)} 元
                            </p>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
                <div style={{ marginTop: 16, paddingTop: 16, borderTop: '1px dashed #d9d9d9', textAlign: 'right' }}>
                  <span style={{ fontSize: 18, fontWeight: 600, color: '#fa8c16' }}>
                    合计：{record.total_price.toFixed(2)} 元
                  </span>
                </div>
              </Card>
            ),
          }}
          onRow={(record) => ({
            onClick: () => {
              const isExpanded = expandedRowKeys.includes(record.id);
              if (isExpanded) {
                setExpandedRowKeys(expandedRowKeys.filter(key => key !== record.id));
              } else {
                setExpandedRowKeys([...expandedRowKeys, record.id]);
              }
            },
            style: { cursor: 'pointer' },
          })}
        />
      )}
    </div>
  );
};

export default Orders;
