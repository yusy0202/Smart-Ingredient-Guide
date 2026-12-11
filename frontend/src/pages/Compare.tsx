import React, { useState, useEffect } from 'react';
import {
  Card,
  Button,
  Table,
  Input,
  Tag,
  Typography,
  Empty,
  Spin,
  message,
  Alert,
  Row,
  Col,
} from 'antd';
import { SearchOutlined, RobotOutlined, DeleteOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { compareFoods, getFoods, getFoodDetail } from '../api';
import type { FoodItem } from '../api';
import { isLoggedIn } from '../utils/auth';
import { toPlainText } from '../utils/formatAi';

const { Title, Text } = Typography;

const Compare: React.FC = () => {
  const navigate = useNavigate();
  const [compareIds, setCompareIds] = useState<number[]>([]);
  const [foods, setFoods] = useState<FoodItem[]>([]);
  const [searchKeyword, setSearchKeyword] = useState('');
  const [searchResults, setSearchResults] = useState<FoodItem[]>([]);
  const [searchLoading, setSearchLoading] = useState(false);
  const [compareResult, setCompareResult] = useState<any>(null);
  const [compareLoading, setCompareLoading] = useState(false);
  const [aiAnalysis, setAiAnalysis] = useState<string>('');

  useEffect(() => {
    const saved = JSON.parse(localStorage.getItem('compare_ids') || '[]');
    if (saved.length > 0) {
      setCompareIds(saved);
      loadCompareFoods(saved);
    }
  }, []);

  const loadCompareFoods = async (ids: number[]) => {
    const loaded: FoodItem[] = [];
    for (const fid of ids) {
      try {
        const res: any = await getFoodDetail(fid);
        const food = res.data || res;
        if (food) {
          // 展平 nutrition 到顶层方便表格渲染
          if (food.nutrition) {
            Object.assign(food, food.nutrition);
          }
          loaded.push(food);
        }
      } catch {
        // ignore
      }
    }
    setFoods(loaded);
  };

  const handleSearch = async () => {
    if (!searchKeyword.trim()) return;
    setSearchLoading(true);
    try {
      const res: any = await getFoods({ keyword: searchKeyword.trim(), page: 1, page_size: 10 });
      setSearchResults(res.data?.items || res.items || []);
    } catch {
      message.error('搜索失败');
    } finally {
      setSearchLoading(false);
    }
  };

  const handleAddToCompare = (food: FoodItem) => {
    if (compareIds.includes(food.id)) {
      message.info('该食品已在对比列表中');
      return;
    }
    if (compareIds.length >= 4) {
      message.warning('最多可对比4个食品');
      return;
    }
    const newIds = [...compareIds, food.id];
    const newFoods = [...foods, food];
    setCompareIds(newIds);
    setFoods(newFoods);
    localStorage.setItem('compare_ids', JSON.stringify(newIds));
    message.success(`已添加 ${food.name} 到对比`);
  };

  const handleRemove = (foodId: number) => {
    const newIds = compareIds.filter((id) => id !== foodId);
    const newFoods = foods.filter((f) => f.id !== foodId);
    setCompareIds(newIds);
    setFoods(newFoods);
    localStorage.setItem('compare_ids', JSON.stringify(newIds));
  };

  const handleCompare = async () => {
    if (compareIds.length < 2) {
      message.warning('请至少选择2个食品进行对比');
      return;
    }
    setCompareLoading(true);
    try {
      const res: any = await compareFoods({ food_ids: compareIds });
      setCompareResult(res.data || res);
      setAiAnalysis(toPlainText(res.data?.analysis || res.analysis || ''));
    } catch {
      message.error('对比分析失败');
    } finally {
      setCompareLoading(false);
    }
  };

  const nutritionFields = [
    { key: 'calories', name: '热量 (kcal)' },
    { key: 'protein', name: '蛋白质 (g)' },
    { key: 'fat', name: '脂肪 (g)' },
    { key: 'carbohydrates', name: '碳水化合物 (g)' },
    { key: 'fiber', name: '膳食纤维 (g)' },
    { key: 'sodium', name: '钠 (mg)' },
    { key: 'sugar', name: '糖 (g)' },
  ];

  const compareColumns = [
    {
      title: '营养成分',
      dataIndex: 'name',
      key: 'name',
      width: 140,
      fixed: 'left' as const,
    },
    ...foods.map((food, index) => ({
      title: (
        <div>
          <Text strong>{food.name}</Text>
          <Button
            type="link"
            danger
            size="small"
            icon={<DeleteOutlined />}
            onClick={() => handleRemove(food.id)}
          />
        </div>
      ),
      dataIndex: `food_${index}`,
      key: `food_${index}`,
      width: 150,
    })),
  ];

  const compareData = nutritionFields.map((field) => {
    const row: any = { key: field.key, name: field.name };
    foods.forEach((food, index) => {
      row[`food_${index}`] = (food as any)[field.key] ?? '-';
    });
    return row;
  });

  return (
    <div>
      <Title level={3}>食品对比</Title>

      <Row gutter={24}>
        <Col xs={24} md={12}>
          {/* 搜索添加 */}
          <Card title="搜索添加食品" style={{ marginBottom: 16 }}>
            <Input.Search
              placeholder="搜索食品名称"
              value={searchKeyword}
              onChange={(e) => setSearchKeyword(e.target.value)}
              onSearch={handleSearch}
              enterButton={<><SearchOutlined /> 搜索</>}
              loading={searchLoading}
              style={{ marginBottom: 16 }}
            />
            {searchResults.length > 0 && (
              <div style={{ maxHeight: 300, overflowY: 'auto' }}>
                {searchResults.map((food) => (
                  <div
                    key={food.id}
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      padding: '8px 0',
                      borderBottom: '1px solid #f0f0f0',
                    }}
                  >
                    <div>
                      <Text strong>{food.name}</Text>
                      {food.brand && (
                        <Text type="secondary" style={{ marginLeft: 8 }}>{food.brand}</Text>
                      )}
                      <div>
                        <Text type="secondary" style={{ fontSize: 12 }}>
                          {food.calories ?? '-'} kcal | 蛋白质 {food.protein ?? '-'}g
                        </Text>
                      </div>
                    </div>
                    <Button
                      size="small"
                      type="primary"
                      disabled={compareIds.includes(food.id)}
                      onClick={() => handleAddToCompare(food)}
                    >
                      {compareIds.includes(food.id) ? '已添加' : '添加'}
                    </Button>
                  </div>
                ))}
              </div>
            )}
          </Card>
        </Col>

        <Col xs={24} md={12}>
          {/* 已选食品列表 */}
          <Card
            title={`已选食品 (${compareIds.length}/4)`}
            style={{ marginBottom: 16 }}
            extra={
              <Button
                type="primary"
                disabled={compareIds.length < 2}
                loading={compareLoading}
                onClick={handleCompare}
              >
                开始对比
              </Button>
            }
          >
            {foods.length > 0 ? (
              foods.map((food) => (
                <div
                  key={food.id}
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    padding: '8px 12px',
                    marginBottom: 8,
                    background: '#fafafa',
                    borderRadius: 6,
                  }}
                >
                  <div>
                    <Text strong>{food.name}</Text>
                    {food.category && (
                      <Tag color="blue" style={{ marginLeft: 8 }}>{food.category}</Tag>
                    )}
                  </div>
                  <Button
                    type="text"
                    danger
                    icon={<DeleteOutlined />}
                    onClick={() => handleRemove(food.id)}
                  />
                </div>
              ))
            ) : (
              <Empty description="请搜索并添加食品" />
            )}
          </Card>
        </Col>
      </Row>

      {/* 对比表格 */}
      {foods.length >= 2 && (
        <Card title="营养成分对比" style={{ marginBottom: 16 }}>
          <Table
            columns={compareColumns}
            dataSource={compareData}
            pagination={false}
            bordered
            size="middle"
            scroll={{ x: 'max-content' }}
          />
        </Card>
      )}

      {/* AI对比分析 */}
      {(aiAnalysis || compareLoading) && (
        <Card
          title={
            <span>
              <RobotOutlined style={{ color: '#1890ff', marginRight: 8 }} />
              AI对比分析建议
            </span>
          }
        >
          <Spin spinning={compareLoading}>
            {aiAnalysis ? (
              <Text style={{ whiteSpace: 'pre-wrap' }}>{aiAnalysis}</Text>
            ) : (
              <Text type="secondary">点击"开始对比"获取AI分析建议</Text>
            )}
          </Spin>
        </Card>
      )}
    </div>
  );
};

export default Compare;
