import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Card, Button, Input, message, Modal, Form, InputNumber } from 'antd';
import { ShoppingCartOutlined, MinusOutlined, PlusOutlined, DeleteOutlined, WarningOutlined } from '@ant-design/icons';
import { getStableImageUrl } from '../utils/foodCategoryMap';
import { createOrder } from '../api';

interface CartItem {
  id: number;
  name: string;
  brand: string;
  price?: number;
  calories?: number;
  image_url?: string;
  nutrition?: {
    calories?: number;
  };
  quantity: number;
}

const Cart: React.FC = () => {
  const [cartItems, setCartItems] = useState<CartItem[]>([]);
  const [isModalVisible, setIsModalVisible] = useState(false);
  const [form] = Form.useForm();
  const navigate = useNavigate();

  useEffect(() => {
    loadCart();

    // 监听购物车更新事件
    const handleCartUpdate = () => {
      loadCart();
    };
    window.addEventListener('cartUpdated', handleCartUpdate);
    return () => window.removeEventListener('cartUpdated', handleCartUpdate);
  }, []);

  const loadCart = () => {
    const cart = JSON.parse(localStorage.getItem('cart') || '[]');
    setCartItems(cart);
  };

  const updateQuantity = (index: number, delta: number) => {
    const newItems = [...cartItems];
    newItems[index].quantity += delta;
    if (newItems[index].quantity < 1) newItems[index].quantity = 1;
    setCartItems(newItems);
    localStorage.setItem('cart', JSON.stringify(newItems));
    window.dispatchEvent(new Event('cartUpdated'));
  };

  const removeItem = (index: number) => {
    const newItems = cartItems.filter((_, i) => i !== index);
    setCartItems(newItems);
    localStorage.setItem('cart', JSON.stringify(newItems));
    window.dispatchEvent(new Event('cartUpdated'));
    message.success('已从购物车移除');
  };

  const clearCart = () => {
    Modal.confirm({
      title: '清空购物车',
      content: '确定要清空购物车吗？',
      icon: <WarningOutlined />,
      okText: '确定',
      cancelText: '取消',
      onOk: () => {
        setCartItems([]);
        localStorage.removeItem('cart');
        window.dispatchEvent(new Event('cartUpdated'));
        message.success('购物车已清空');
      },
    });
  };

  const handleCheckout = () => {
    if (cartItems.length === 0) {
      message.warning('购物车为空');
      return;
    }
    setIsModalVisible(true);
  };

  const handleSubmitOrder = async (values: {
    receiver_name: string;
    receiver_phone: string;
    receiver_address: string;
    remark?: string;
  }) => {
    try {
      // 创建订单数据
      const orderData = {
        items: cartItems.map(item => ({
          food_id: item.id,
          quantity: item.quantity,
        })),
        receiver_name: values.receiver_name,
        receiver_phone: values.receiver_phone,
        receiver_address: values.receiver_address,
        remark: values.remark,
      };

      const res: any = await createOrder(orderData);
      message.success('订单创建成功！');
      setIsModalVisible(false);
      setCartItems([]);
      localStorage.removeItem('cart');
      window.dispatchEvent(new Event('cartUpdated'));
      // 跳转到订单页面
      navigate('/orders');
    } catch (error) {
      message.error('创建订单失败');
    }
  };

  const getPrice = (item: CartItem) => {
    // 使用食品的实际价格
    if (item.price && item.price > 0) {
      return item.price;
    }
    // 如果没有设置价格，使用默认价格
    return 0;
  };

  const totalPrice = cartItems.reduce((sum, item) => {
    return sum + getPrice(item) * item.quantity;
  }, 0);

  return (
    <div style={{ padding: '24px', maxWidth: 1200, margin: '0 auto' }}>
      {/* 页面标题 */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 24 }}>
        <ShoppingCartOutlined style={{ fontSize: 32, color: '#52c41a' }} />
        <div>
          <h1 style={{ fontSize: 24, fontWeight: 600, margin: 0 }}>购物车</h1>
          <p style={{ color: '#999', margin: '4px 0 0' }}>共 {cartItems.length} 件商品</p>
        </div>
      </div>

      {cartItems.length === 0 ? (
        <Card style={{ textAlign: 'center', padding: 60 }}>
          <ShoppingCartOutlined style={{ fontSize: 64, color: '#d9d9d9', marginBottom: 16 }} />
          <p style={{ fontSize: 16, color: '#999' }}>购物车空空如也</p>
          <Button
            type="primary"
            style={{ marginTop: 16 }}
            onClick={() => navigate('/')}
          >
            去逛逛
          </Button>
        </Card>
      ) : (
        <div style={{ display: 'flex', gap: 24 }}>
          {/* 购物车列表 */}
          <div style={{ flex: 1 }}>
            <Card
              title="商品列表"
              extra={
                <Button type="text" danger onClick={clearCart}>
                  <DeleteOutlined /> 清空购物车
                </Button>
              }
            >
              <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                {cartItems.map((item, index) => (
                  <div
                    key={item.id}
                    style={{
                      display: 'flex',
                      gap: 16,
                      padding: 16,
                      border: '1px solid #f0f0f0',
                      borderRadius: 12,
                      backgroundColor: '#fff',
                    }}
                  >
                    {/* 图片 */}
                    <div style={{ width: 100, height: 100, borderRadius: 8, overflow: 'hidden', flexShrink: 0 }}>
                      <img
                        src={item.image_url || getStableImageUrl(item.name, item.brand)}
                        alt={item.name}
                        style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                      />
                    </div>

                    {/* 商品信息 */}
                    <div style={{ flex: 1 }}>
                      <h3 style={{ margin: '0 0 8px', fontSize: 16, fontWeight: 500 }}>
                        {item.name}
                      </h3>
                      <p style={{ margin: '0 0 12px', color: '#999', fontSize: 13 }}>
                        {item.brand || '无品牌'}
                      </p>
                      <p style={{ margin: '0 0 12px', color: '#fa8c16', fontSize: 16, fontWeight: 600 }}>
                        {getPrice(item).toFixed(2)} 元
                      </p>

                      {/* 数量控制 */}
                      <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                        <div style={{ display: 'flex', alignItems: 'center', border: '1px solid #d9d9d9', borderRadius: 6 }}>
                          <Button
                            type="text"
                            icon={<MinusOutlined />}
                            onClick={() => updateQuantity(index, -1)}
                            style={{ padding: '4px 12px' }}
                          />
                          <InputNumber
                            value={item.quantity}
                            onChange={(val) => {
                              const newItems = [...cartItems];
                              newItems[index].quantity = val || 1;
                              setCartItems(newItems);
                              localStorage.setItem('cart', JSON.stringify(newItems));
                            }}
                            min={1}
                            style={{ width: 60, textAlign: 'center', border: 'none' }}
                          />
                          <Button
                            type="text"
                            icon={<PlusOutlined />}
                            onClick={() => updateQuantity(index, 1)}
                            style={{ padding: '4px 12px' }}
                          />
                        </div>
                        <Button
                          type="text"
                          danger
                          onClick={() => removeItem(index)}
                        >
                          删除
                        </Button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </Card>
          </div>

          {/* 结算栏 */}
          <div style={{ width: 360, flexShrink: 0 }}>
            <Card title="结算信息">
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 12 }}>
                <span style={{ color: '#999' }}>商品数量</span>
                <span>{cartItems.reduce((sum, item) => sum + item.quantity, 0)} 件</span>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 12 }}>
                <span style={{ color: '#999' }}>商品总价</span>
                <span>{totalPrice.toFixed(2)} 元</span>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 12, paddingTop: 12, borderTop: '1px dashed #d9d9d9' }}>
                <span style={{ fontWeight: 600 }}>应付金额</span>
                <span style={{ color: '#fa8c16', fontSize: 20, fontWeight: 600 }}>
                  {totalPrice.toFixed(2)} 元
                </span>
              </div>
              <Button
                type="primary"
                size="large"
                style={{
                  width: '100%',
                  height: 44,
                  borderRadius: 8,
                  background: 'linear-gradient(135deg, #52c41a 0%, #389e0d 100%)',
                  border: 'none',
                }}
                onClick={handleCheckout}
              >
                确认订单
              </Button>
            </Card>
          </div>
        </div>
      )}

      {/* 订单提交弹窗 */}
      <Modal
        title="提交订单"
        open={isModalVisible}
        onCancel={() => setIsModalVisible(false)}
        footer={null}
        width={600}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmitOrder}
          initialValues={{
            receiver_name: '',
            receiver_phone: '',
            receiver_address: '',
            remark: '',
          }}
        >
          <Form.Item
            name="receiver_name"
            label="收货人姓名"
            rules={[{ required: true, message: '请输入收货人姓名' }]}
          >
            <Input placeholder="请输入收货人姓名" />
          </Form.Item>
          <Form.Item
            name="receiver_phone"
            label="收货人手机号"
            rules={[{ required: true, message: '请输入收货人手机号' }]}
          >
            <Input placeholder="请输入收货人手机号" />
          </Form.Item>
          <Form.Item
            name="receiver_address"
            label="收货地址"
            rules={[{ required: true, message: '请输入收货地址' }]}
          >
            <Input.TextArea placeholder="请输入详细收货地址" rows={3} />
          </Form.Item>
          <Form.Item
            name="remark"
            label="订单备注"
          >
            <Input.TextArea placeholder="请输入订单备注（选填）" rows={2} />
          </Form.Item>

          {/* 订单商品列表 */}
          <div style={{ marginBottom: 16 }}>
            <p style={{ fontWeight: 500, marginBottom: 12 }}>商品清单</p>
            <div style={{ maxHeight: 200, overflowY: 'auto' }}>
              {cartItems.map(item => (
                <div key={item.id} style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0', borderBottom: '1px solid #f0f0f0' }}>
                  <span>{item.name} x {item.quantity}</span>
                  <span>{(getPrice(item) * item.quantity).toFixed(2)} 元</span>
                </div>
              ))}
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', paddingTop: 12, fontWeight: 600 }}>
              <span>合计</span>
              <span style={{ color: '#fa8c16', fontSize: 18 }}>{totalPrice.toFixed(2)} 元</span>
            </div>
          </div>

          <Form.Item>
            <Button type="primary" htmlType="submit" style={{ width: '100%', height: 44 }}>
              提交订单
            </Button>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default Cart;
