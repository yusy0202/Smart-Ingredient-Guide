import React, { useState, useEffect } from 'react';
import { Card, Button, Select, message, Tag, Table, Input } from 'antd';
import { FileTextOutlined, ClockCircleOutlined, CheckCircleOutlined, CloseCircleOutlined, TruckOutlined, SearchOutlined } from '@ant-design/icons';
import request from '../utils/request';
import { getStableImageUrl } from '../utils/foodCategoryMap';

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

const AdminOrders: React.FC = () => {
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(false);
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [orderNoSearch, setOrderNoSearch] = useState<string>('');
  const [userIdSearch, setUserIdSearch] = useState<string>('');

  const statusMap: Record<string, { label: string; color: string; icon: React.ReactNode }> = {
    pending: { label: '待支付', color: 'orange', icon: <ClockCircleOutlined /> },
    paid: { label: '已支付', color: 'blue', icon: <CheckCircleOutlined /> },
    shipped: { label: '已发货', color: 'cyan', icon: <TruckOutlined /> },
    completed: { label: '已完成', color: 'green', icon: <FileTextOutlined /> },
    cancelled: { label: '已取消', color: 'red', icon: <CloseCircleOutlined /> },
  };

  const statusTransitions: Record<string, { value: string; label: string }[]> = {
    pending: [
      { value: 'paid', label: '确认支付' },
      { value: 'cancelled', label: '取消订单' },
    ],
    paid: [
      { value: 'shipped', label: '确认发货' },
      { value: 'cancelled', label: '取消订单' },
    ],
    shipped: [
      { value: 'completed', label: '确认完成' },
    ],
    completed: [],
    cancelled: [],
  };

  useEffect(() => {
    loadOrders();
  }, [statusFilter]);

  const loadOrders = async () => {
    setLoading(true);
    try {
      const params: any = {};
      if (statusFilter !== 'all') {
        params.status = statusFilter;
      }
      if (orderNoSearch.trim()) {
        params.order_no = orderNoSearch.trim();
      }
      if (userIdSearch.trim()) {
        params.user_id = parseInt(userIdSearch.trim(), 10);
      }
      const res: any = await request.get('/orders/', { params });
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

  const columns = [
    {
      title: '订单编号',
      dataIndex: 'order_no',
      key: 'order_no',
      ellipsis: true,
    },
    {
      title: '用户ID',
      dataIndex: 'user_id',
      key: 'user_id',
      width: 80,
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
        const transitions = statusTransitions[record.status];
        if (!transitions || transitions.length === 0) {
          return null;
        }

        return (
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            {transitions.map(t => (
              <Button
                key={t.value}
                onClick={() => handleUpdateStatus(record.id, t.value, t.label)}
                style={{ 
                  padding: '4px 12px', 
                  fontSize: 12,
                  border: '1px solid #d9d9d9',
                  borderRadius: 4,
                  background: '#fff',
                }}
              >
                {t.label}
              </Button>
            ))}
          </div>
        );
      },
    },
  ];

  return (
    <div style={{ padding: '24px', maxWidth: 1400, margin: '0 auto' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 24 }}>
        <FileTextOutlined style={{ fontSize: 32, color: '#1890ff' }} />
        <div>
          <h1 style={{ fontSize: 24, fontWeight: 600, margin: 0 }}>订单管理</h1>
          <p style={{ color: '#999', margin: '4px 0 0' }}>共 {orders.length} 个订单（管理员可查看所有订单）</p>
        </div>
      </div>

      <div style={{ marginBottom: 24, display: 'flex', gap: 12, alignItems: 'center', flexWrap: 'wrap' }}>
        <Input
          placeholder="订单编号搜索"
          value={orderNoSearch}
          onChange={(e) => setOrderNoSearch(e.target.value)}
          style={{ width: 200 }}
          prefix={<SearchOutlined />}
          onPressEnter={loadOrders}
        />
        <Input
          placeholder="用户ID搜索"
          value={userIdSearch}
          onChange={(e) => setUserIdSearch(e.target.value)}
          style={{ width: 150 }}
          prefix={<SearchOutlined />}
          onPressEnter={loadOrders}
        />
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
        <Button onClick={loadOrders}>搜索</Button>
        <Button onClick={() => {
          setOrderNoSearch('');
          setUserIdSearch('');
          setStatusFilter('all');
          loadOrders();
        }}>重置</Button>
      </div>

      <Card>
        <Table
          dataSource={orders}
          columns={columns}
          rowKey="id"
          loading={loading}
          pagination={{ pageSize: 10 }}
          expandable={{
            expandedRowRender: (record: Order) => (
              <div style={{ padding: 16 }}>
                <h4 style={{ margin: '0 0 12px' }}>订单详情</h4>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
                  <div>
                    <p><strong>订单编号：</strong>{record.order_no}</p>
                    <p><strong>用户ID：</strong>{record.user_id}</p>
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
              </div>
            ),
          }}
        />
      </Card>
    </div>
  );
};

export default AdminOrders;
