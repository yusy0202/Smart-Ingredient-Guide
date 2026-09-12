import React, { useState, useEffect } from 'react';
import { Card, Button, Form, Input, Select, message, Modal, Table, Tag, Popconfirm, InputNumber } from 'antd';
import { PlusOutlined, EditOutlined, DeleteOutlined, SearchOutlined } from '@ant-design/icons';
import request from '../utils/request';
import { getStableImageUrl } from '../utils/foodCategoryMap';

interface FoodItem {
  id: number;
  name: string;
  brand?: string;
  category?: string;
  image_url?: string;
  buy_url?: string;
  ingredients?: string;
  allergens?: string[];
  description?: string;
  is_active: boolean;
  calories?: number;
  protein?: number;
  fat?: number;
  carbohydrates?: number;
  fiber?: number;
  sugar?: number;
  sodium?: number;
  price?: number;
  created_at?: string;
}

const { TextArea } = Input;

const AdminFoods: React.FC = () => {
  const [foods, setFoods] = useState<FoodItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [isModalVisible, setIsModalVisible] = useState(false);
  const [form] = Form.useForm();
  const [editingId, setEditingId] = useState<number | null>(null);
  const [searchKeyword, setSearchKeyword] = useState('');

  const categories = ['谷物', '乳制品', '肉类', '蔬菜', '水果', '零食', '饮料', '调味品', '其他'];
  const allergensOptions = [
    { label: '牛奶', value: 'milk' },
    { label: '小麦', value: 'wheat' },
    { label: '大豆', value: 'soybeans' },
    { label: '鸡蛋', value: 'eggs' },
    { label: '鱼类', value: 'fish' },
    { label: '甲壳类', value: 'shellfish' },
    { label: '花生', value: 'peanuts' },
    { label: '坚果', value: 'tree_nuts' },
  ];

  useEffect(() => {
    loadFoods();
  }, []);

  const loadFoods = async (keyword = '') => {
    setLoading(true);
    try {
      // 管理员查看所有食品（含已下架）
      const params: any = { page_size: 100, show_all: true };
      if (keyword) {
        params.keyword = keyword;
      }
      const res: any = await request.get('/foods', { params });
      // 处理分页数据格式
      const data = res.data || {};
      setFoods(data.items || data || []);
    } catch {
      message.error('获取食品列表失败');
    } finally {
      setLoading(false);
    }
  };

  const handleAddFood = () => {
    form.resetFields();
    setEditingId(null);
    setIsModalVisible(true);
  };

  const handleSearch = () => {
    loadFoods(searchKeyword);
  };

  const handleResetSearch = () => {
    setSearchKeyword('');
    loadFoods('');
  };

  const handleEditFood = (food: FoodItem) => {
    form.setFieldsValue({
      name: food.name,
      brand: food.brand,
      category: food.category,
      buy_url: food.buy_url,
      ingredients: food.ingredients,
      allergens: food.allergens || [],
      description: food.description,
      is_active: food.is_active,
      price: food.price || 0,
      calories: food.calories,
      protein: food.protein,
      fat: food.fat,
      carbohydrates: food.carbohydrates,
      fiber: food.fiber,
      sugar: food.sugar,
      sodium: food.sodium,
    });
    setEditingId(food.id);
    setIsModalVisible(true);
  };

  const handleToggleStatus = async (id: number, currentStatus: boolean) => {
    try {
      const res: any = await request.put(`/foods/${id}/status`);
      if (res.code === 200) {
        message.success(res.data.message || (currentStatus ? '已下架' : '已上架'));
        loadFoods();
      } else {
        message.error(res.message || '操作失败');
      }
    } catch {
      message.error('操作失败');
    }
  };

  const handleDeleteFood = async (id: number) => {
    try {
      const res: any = await request.delete(`/foods/${id}`);
      if (res.code === 200) {
        message.success('删除成功');
        loadFoods();
      } else {
        message.error(res.message || '删除失败');
      }
    } catch {
      message.error('删除失败');
    }
  };

  const handleSubmit = async (values: any) => {
    try {
      const data = {
        name: values.name,
        brand: values.brand,
        category: values.category,
        buy_url: values.buy_url,
        ingredients: values.ingredients,
        allergens: values.allergens,
        description: values.description,
        is_active: values.is_active,
        price: values.price || 0,
        nutrition: {
          calories: values.calories,
          protein: values.protein,
          fat: values.fat,
          carbohydrates: values.carbohydrates,
          fiber: values.fiber,
          sugar: values.sugar,
          sodium: values.sodium,
        },
      };

      let res: any;
      if (editingId) {
        res = await request.put(`/foods/${editingId}`, data);
        message.success('更新成功');
      } else {
        res = await request.post('/foods', data);
        message.success('添加成功');
      }

      if (res.code === 200) {
        setIsModalVisible(false);
        loadFoods();
      }
    } catch (error: any) {
      message.error(error.response?.data?.message || '操作失败');
    }
  };

  const columns = [
    {
      title: '图片',
      dataIndex: 'image_url',
      key: 'image_url',
      width: 80,
      render: (url: string, record: FoodItem) => (
        <img
          src={url || getStableImageUrl(record.name, record.brand)}
          alt={record.name}
          style={{ width: 60, height: 60, objectFit: 'cover', borderRadius: 8 }}
        />
      ),
    },
    {
      title: '食品名称',
      dataIndex: 'name',
      key: 'name',
      ellipsis: true,
    },
    {
      title: '品牌',
      dataIndex: 'brand',
      key: 'brand',
      ellipsis: true,
    },
    {
      title: '分类',
      dataIndex: 'category',
      key: 'category',
      render: (category: string) => (
        <Tag color="blue">{category || '未分类'}</Tag>
      ),
    },
    {
      title: '状态',
      dataIndex: 'is_active',
      key: 'is_active',
      render: (active: boolean, record: FoodItem) => (
        <Button
          type="link"
          onClick={() => handleToggleStatus(record.id, active)}
          style={{ padding: 0, height: 'auto', lineHeight: 'inherit' }}
        >
          <Tag color={active ? 'green' : 'red'}>{active ? '已上架' : '已下架'}</Tag>
        </Button>
      ),
    },
    {
      title: '热量',
      dataIndex: 'calories',
      key: 'calories',
      render: (calories: number) => `${calories || 0} kcal`,
    },
    {
      title: '操作',
      key: 'action',
      render: (_: unknown, record: FoodItem) => (
        <div style={{ display: 'flex', gap: 8 }}>
          <Button
            type="text"
            icon={<EditOutlined />}
            onClick={() => handleEditFood(record)}
          >
            编辑
          </Button>
          <Popconfirm
            title="确定要删除这个食品吗？"
            onConfirm={() => handleDeleteFood(record.id)}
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

  return (
    <div style={{ padding: '24px', maxWidth: 1200, margin: '0 auto' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 24 }}>
        <PlusOutlined style={{ fontSize: 32, color: '#1890ff' }} />
        <div>
          <h1 style={{ fontSize: 24, fontWeight: 600, margin: 0 }}>食品管理</h1>
          <p style={{ color: '#999', margin: '4px 0 0' }}>共 {foods.length} 个食品</p>
        </div>
      </div>

      <div style={{ marginBottom: 24, display: 'flex', gap: 12, alignItems: 'center' }}>
        <Input
          placeholder="搜索食品名称或品牌"
          value={searchKeyword}
          onChange={(e) => setSearchKeyword(e.target.value)}
          onPressEnter={handleSearch}
          style={{ width: 300 }}
          prefix={<SearchOutlined />}
        />
        <Button type="primary" onClick={handleSearch}>
          搜索
        </Button>
        <Button onClick={handleResetSearch}>
          重置
        </Button>
      </div>

      <div style={{ marginBottom: 24 }}>
        <Button
          type="primary"
          icon={<PlusOutlined />}
          onClick={handleAddFood}
        >
          添加食品
        </Button>
      </div>

      <Card>
        <Table
          dataSource={foods}
          columns={columns}
          rowKey="id"
          loading={loading}
          pagination={{ pageSize: 10 }}
        />
      </Card>

      <Modal
        title={editingId ? '编辑食品' : '添加食品'}
        open={isModalVisible}
        onCancel={() => setIsModalVisible(false)}
        footer={null}
        width={700}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
          initialValues={{
            is_active: true,
            allergens: [],
          }}
        >
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
            <Form.Item
              name="name"
              label="食品名称"
              rules={[{ required: true, message: '请输入食品名称' }]}
            >
              <Input placeholder="请输入食品名称" />
            </Form.Item>
            <Form.Item name="brand" label="品牌">
              <Input placeholder="请输入品牌名称" />
            </Form.Item>
            <Form.Item name="category" label="分类">
              <Select
                options={categories.map(c => ({ value: c, label: c }))}
                placeholder="请选择分类"
              />
            </Form.Item>
            <Form.Item name="buy_url" label="购买链接">
              <Input placeholder="请输入购买链接" />
            </Form.Item>
          </div>

          <Form.Item name="ingredients" label="成分列表">
            <TextArea placeholder="请输入成分列表" rows={2} />
          </Form.Item>

          <Form.Item name="allergens" label="过敏原">
            <Select
              mode="multiple"
              options={allergensOptions}
              placeholder="请选择过敏原（可多选）"
            />
          </Form.Item>

          <Form.Item name="description" label="食品描述">
            <TextArea placeholder="请输入食品描述" rows={3} />
          </Form.Item>

          <div style={{ borderTop: '1px solid #f0f0f0', paddingTop: 16, marginBottom: 16 }}>
            <h3 style={{ margin: '0 0 12px', fontSize: 14, fontWeight: 500 }}>营养成分</h3>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16 }}>
              <Form.Item name="calories" label="热量(kcal)">
                <InputNumber min={0} placeholder="0" />
              </Form.Item>
              <Form.Item name="protein" label="蛋白质(g)">
                <InputNumber min={0} step={0.1} placeholder="0" />
              </Form.Item>
              <Form.Item name="fat" label="脂肪(g)">
                <InputNumber min={0} step={0.1} placeholder="0" />
              </Form.Item>
              <Form.Item name="carbohydrates" label="碳水(g)">
                <InputNumber min={0} step={0.1} placeholder="0" />
              </Form.Item>
              <Form.Item name="fiber" label="膳食纤维(g)">
                <InputNumber min={0} step={0.1} placeholder="0" />
              </Form.Item>
              <Form.Item name="sugar" label="糖(g)">
                <InputNumber min={0} step={0.1} placeholder="0" />
              </Form.Item>
              <Form.Item name="sodium" label="钠(mg)">
                <InputNumber min={0} placeholder="0" />
              </Form.Item>
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
            <Form.Item name="price" label="价格(元)">
              <InputNumber min={0} step={0.01} placeholder="0.00" style={{ width: '100%' }} />
            </Form.Item>
            <Form.Item name="is_active" label="状态">
              <Select
                options={[
                  { value: true, label: '已上架' },
                  { value: false, label: '已下架' },
                ]}
              />
            </Form.Item>
          </div>

          <div style={{ display: 'flex', gap: 12, justifyContent: 'flex-end' }}>
            <Button onClick={() => setIsModalVisible(false)}>
              取消
            </Button>
            <Button type="primary" htmlType="submit">
              {editingId ? '保存修改' : '添加食品'}
            </Button>
          </div>
        </Form>
      </Modal>
    </div>
  );
};

export default AdminFoods;
