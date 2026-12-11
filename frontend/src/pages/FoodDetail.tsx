import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Card,
  Row,
  Col,
  Tag,
  Button,
  Typography,
  Spin,
  Alert,
  message,
  Modal,
} from 'antd';
import {
  ArrowLeftOutlined,
  SwapOutlined,
  RobotOutlined,
  WarningOutlined,
  FireOutlined,
  ThunderboltOutlined,
  HeartOutlined,
  AppleOutlined,
  ShoppingCartOutlined,
} from '@ant-design/icons';
import { getFoodDetail, getNutritionAnalysis, translateAllergens, getAllergenSource } from '../api';
import type { FoodItem } from '../api';
import NutritionTable from '../components/NutritionTable';
import { isLoggedIn } from '../utils/auth';
import { getCategoryStyle, getStableImageUrl } from '../utils/foodCategoryMap';
import { toPlainText } from '../utils/formatAi';
import { useUser } from '../contexts/UserContext';
import { checkFoodWarnings } from '../utils/healthCheck';

const { Title, Text, Paragraph } = Typography;

const tagColorMap: Record<string, string> = {
  '高蛋白': 'green',
  '低脂': 'blue',
  '低卡': 'cyan',
  '低糖': 'purple',
  '高纤维': 'orange',
  '无麸质': 'geekblue',
  '低钠': 'magenta',
};

const FoodDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { isAdmin, healthProfile } = useUser();
  const [food, setFood] = useState<FoodItem | null>(null);
  const [loading, setLoading] = useState(true);
  const [aiAnalysis, setAiAnalysis] = useState<string>('');
  const [aiLoading, setAiLoading] = useState(false);

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    getFoodDetail(Number(id))
      .then((res: any) => {
        const rawFood = res.data || res;
        if (rawFood.nutrition) {
          Object.assign(rawFood, rawFood.nutrition);
        }
        setFood(rawFood);
      })
      .catch(() => {
        message.error('获取食品详情失败');
      })
      .finally(() => {
        setLoading(false);
      });
  }, [id]);

  const handleAiAnalysis = () => {
    if (!id) return;
    if (!isLoggedIn()) {
      message.warning('请先登录后使用AI分析功能');
      navigate('/login');
      return;
    }
    setAiLoading(true);
    getNutritionAnalysis({ food_id: Number(id) })
      .then((res: any) => {
        setAiAnalysis(toPlainText(res.data?.analysis || res.analysis || res.data || '暂无分析结果'));
      })
      .catch(() => {
        message.error('AI分析请求失败');
      })
      .finally(() => {
        setAiLoading(false);
      });
  };

  const handleAddCompare = () => {
    const compareIds = JSON.parse(localStorage.getItem('compare_ids') || '[]');
    if (compareIds.includes(Number(id))) {
      message.info('该食品已在对比列表中');
      return;
    }
    if (compareIds.length >= 4) {
      message.warning('最多可对比4个食品');
      return;
    }
    compareIds.push(Number(id));
    localStorage.setItem('compare_ids', JSON.stringify(compareIds));
    message.success('已添加到对比列表');
  };

  const categoryStyle = food ? getCategoryStyle(food.category) : null;
  
  // 检查食品警告（仅普通用户检查）
  const warnings = (!isAdmin && food) ? checkFoodWarnings(food, healthProfile) : [];
  const hasWarnings = warnings.length > 0;

  // 计算与用户健康档案相关的食品过敏原
  const getUserAllergenMatches = () => {
    if (!food || isAdmin || !healthProfile || !healthProfile.allergies || !food.allergens) {
      return [];
    }
    return healthProfile.allergies.filter((allergen: string) => food.allergens!.includes(allergen));
  };
  const matchedAllergens = getUserAllergenMatches();
  
  const handleAddToCart = () => {
    if (!food) return;
    
    if (hasWarnings) {
      Modal.confirm({
        title: '⚠️ 健康提醒',
        icon: <WarningOutlined style={{ color: '#faad14' }} />,
        content: (
          <div>
            <Text strong>该食品可能不适合您食用：</Text>
            <div style={{ marginTop: 12 }}>
              {warnings.map((warning, index) => (
                <Tag
                  key={index}
                  color={warning.type === 'allergen' ? 'red' : 'orange'}
                  style={{ marginBottom: 4 }}
                >
                  <WarningOutlined /> {warning.message}
                </Tag>
              ))}
            </div>
            <Text type="secondary" style={{ display: 'block', marginTop: 8 }}>
              建议您谨慎食用或选择其他食品。
            </Text>
          </div>
        ),
        okText: '仍然添加',
        cancelText: '取消',
        onOk: () => {
          addToCart();
        },
        onCancel: () => {
          message.info('已取消添加');
        },
      });
    } else {
      addToCart();
    }
  };
  
  const addToCart = () => {
    if (!food) return;
    const cart = JSON.parse(localStorage.getItem('cart') || '[]');
    const existingItem = cart.find((item: any) => item.id === food.id);
    if (existingItem) {
      existingItem.quantity = (existingItem.quantity || 1) + 1;
      message.success('数量已增加');
    } else {
      cart.push({ ...food, quantity: 1 });
      message.success('已添加到购物车');
    }
    localStorage.setItem('cart', JSON.stringify(cart));
    window.dispatchEvent(new Event('cartUpdated'));
  };

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: 80 }}>
        <Spin size="large">
          <div>加载中...</div>
        </Spin>
      </div>
    );
  }

  if (!food || !categoryStyle) {
    return (
      <div style={{ textAlign: 'center', padding: 80 }}>
        <Text type="secondary">食品信息未找到</Text>
        <br />
        <Button type="link" onClick={() => navigate('/')}>
          返回首页
        </Button>
      </div>
    );
  }

  return (
    <div>
      <Button
        type="link"
        icon={<ArrowLeftOutlined />}
        onClick={() => navigate(-1)}
        style={{ marginBottom: 24, paddingLeft: 0 }}
      >
        返回
      </Button>

      <Row gutter={24}>
        {/* 左侧：基本信息 */}
        <Col xs={24} md={10}>
          <Card
            style={{
              borderRadius: 16,
              border: 'none',
              boxShadow: '0 8px 32px rgba(0,0,0,0.08)',
              overflow: 'hidden',
            }}
          >
            {/* 图片区域 */}
            <div
              style={{
                position: 'relative',
                height: 280,
                borderRadius: 12,
                marginBottom: 20,
                overflow: 'hidden',
                background: '#f5f5f5',
              }}
            >
              {food.image_url ? (
                <img
                  src={food.image_url}
                  alt={food.name}
                  style={{
                    width: '100%',
                    height: '100%',
                    objectFit: 'cover',
                  }}
                />
              ) : (
                <img
                  src={getStableImageUrl(food.name, food.brand, 600, 600)}
                  alt={food.name}
                  style={{
                    width: '100%',
                    height: '100%',
                    objectFit: 'cover',
                  }}
                />
              )}

              {/* 类别emoji装饰 */}
              <div
                style={{
                  position: 'absolute',
                  top: 16,
                  right: 16,
                  width: 48,
                  height: 48,
                  background: 'rgba(255,255,255,0.9)',
                  borderRadius: '50%',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: 24,
                  boxShadow: '0 4px 16px rgba(0,0,0,0.12)',
                }}
              >
                {categoryStyle.emoji}
              </div>
            </div>

            {/* 食品名称和品牌 */}
            <div style={{ display: 'flex', alignItems: 'baseline', marginBottom: 8 }}>
              <Title level={3} style={{ marginBottom: 0, color: '#1f1f1f' }}>
                {food.name}
              </Title>
              {food.price && food.price > 0 && (
                <Text style={{ marginLeft: 12, fontSize: 20, color: '#ff4d4f', fontWeight: 'bold' }}>
                  {'\u00A5'}{food.price.toFixed(2)}
                </Text>
              )}
            </div>
            {food.brand && (
              <Text type="secondary" style={{ fontSize: 14, display: 'block', marginBottom: 12 }}>
                品牌：{food.brand}
              </Text>
            )}
            {food.category && (
              <Tag
                style={{
                  borderRadius: 8,
                  padding: '4px 14px',
                  fontSize: 13,
                  marginBottom: 16,
                  border: 'none',
                  background: `${categoryStyle.textColor}15`,
                  color: categoryStyle.textColor,
                  fontWeight: 500,
                }}
              >
                {food.category}
              </Tag>
            )}

            {/* 健康指标概览 */}
            <div style={{ marginBottom: 20 }}>
              <Title level={5} style={{ marginBottom: 12, color: '#666' }}>营养指标概览</Title>
              <Row gutter={16}>
                <Col span={12}>
                  <div
                    style={{
                      background: '#fff2f0',
                      borderRadius: 12,
                      padding: 16,
                      textAlign: 'center',
                    }}
                  >
                    <FireOutlined style={{ color: '#ff4d4f', fontSize: 24, marginBottom: 8 }} />
                    <div>
                      <Text strong style={{ fontSize: 20 }}>{food.calories ?? '-'} </Text>
                      <Text type="secondary" style={{ fontSize: 12 }}>kcal</Text>
                    </div>
                    <Text type="secondary" style={{ fontSize: 12 }}>热量</Text>
                  </div>
                </Col>
                <Col span={12}>
                  <div
                    style={{
                      background: '#fffbe6',
                      borderRadius: 12,
                      padding: 16,
                      textAlign: 'center',
                    }}
                  >
                    <ThunderboltOutlined style={{ color: '#faad14', fontSize: 24, marginBottom: 8 }} />
                    <div>
                      <Text strong style={{ fontSize: 20 }}>{food.protein ?? '-'} </Text>
                      <Text type="secondary" style={{ fontSize: 12 }}>g</Text>
                    </div>
                    <Text type="secondary" style={{ fontSize: 12 }}>蛋白质</Text>
                  </div>
                </Col>
                <Col span={12}>
                  <div
                    style={{
                      background: '#e6f7ff',
                      borderRadius: 12,
                      padding: 16,
                      textAlign: 'center',
                    }}
                  >
                    <HeartOutlined style={{ color: '#1890ff', fontSize: 24, marginBottom: 8 }} />
                    <div>
                      <Text strong style={{ fontSize: 20 }}>{food.fat ?? '-'} </Text>
                      <Text type="secondary" style={{ fontSize: 12 }}>g</Text>
                    </div>
                    <Text type="secondary" style={{ fontSize: 12 }}>脂肪</Text>
                  </div>
                </Col>
                <Col span={12}>
                  <div
                    style={{
                      background: '#f6ffed',
                      borderRadius: 12,
                      padding: 16,
                      textAlign: 'center',
                    }}
                  >
                    <AppleOutlined style={{ color: '#52c41a', fontSize: 24, marginBottom: 8 }} />
                    <div>
                      <Text strong style={{ fontSize: 20 }}>{food.sugar ?? '-'} </Text>
                      <Text type="secondary" style={{ fontSize: 12 }}>g</Text>
                    </div>
                    <Text type="secondary" style={{ fontSize: 12 }}>糖分</Text>
                  </div>
                </Col>
              </Row>
            </div>

            {/* 健康标签 */}
            {food.health_tags && food.health_tags.length > 0 && (
              <div style={{ marginBottom: 20 }}>
                <Text strong style={{ fontSize: 14 }}>健康标签：</Text>
                <div style={{ marginTop: 8 }}>
                  {food.health_tags.map((tag) => (
                    <Tag
                      key={tag}
                      color={tagColorMap[tag] || 'default'}
                      style={{
                        marginBottom: 6,
                        borderRadius: 6,
                        padding: '4px 12px',
                        fontSize: 13,
                      }}
                    >
                      {tag}
                    </Tag>
                  ))}
                </div>
              </div>
            )}

            {/* 过敏原提示 - 仅当食品含用户过敏原时显示 */}
            {matchedAllergens.length > 0 && food && food.allergens && (
              <Alert
                type="warning"
                showIcon
                icon={<WarningOutlined />}
                message="⚠️ 过敏原提示"
                description={
                  <div>
                    <div style={{ marginBottom: 8 }}>
                      <Text>该食品含有您的过敏原：</Text>
                      {translateAllergens(matchedAllergens).map((a) => (
                        <Tag key={a} color="warning" style={{ marginBottom: 4 }}>{a}</Tag>
                      ))}
                    </div>
                    <div style={{ fontSize: 12, color: '#8c8c8c' }}>
                      <Text type="secondary">过敏原来源说明：</Text>
                      <ul style={{ margin: '4px 0 0 0', paddingLeft: 20 }}>
                        {translateAllergens(matchedAllergens).map((a) => (
                          <li key={a}>{getAllergenSource(a)}</li>
                        ))}
                      </ul>
                    </div>
                  </div>
                }
                style={{
                  marginBottom: 20,
                  borderRadius: 12,
                  borderColor: '#ffa39e',
                  backgroundColor: '#fff2f0',
                }}
              />
            )}
            
            {/* 健康警告提示 */}
            {hasWarnings && (
              <Alert
                type="error"
                showIcon
                icon={<WarningOutlined />}
                message="⚠️ 健康提醒"
                description={
                  <div>
                    {warnings.map((warning, index) => (
                      <Tag
                        key={index}
                        color={warning.type === 'allergen' ? 'red' : 'orange'}
                        style={{ marginBottom: 4 }}
                      >
                        {warning.message}
                      </Tag>
                    ))}
                    <div style={{ marginTop: 8 }}>
                      <Text type="secondary" style={{ fontSize: 12 }}>
                        该食品可能不适合您食用，请谨慎选择
                      </Text>
                    </div>
                  </div>
                }
                style={{
                  marginBottom: 20,
                  borderRadius: 12,
                  borderColor: '#ff7875',
                  backgroundColor: '#fff1f0',
                }}
              />
            )}

            {/* 操作按钮 */}
            <div style={{ display: 'flex', gap: 12 }}>
              {!isAdmin && (
                <Button
                  type="primary"
                  icon={<ShoppingCartOutlined />}
                  onClick={handleAddToCart}
                  style={{
                    flex: 1,
                    borderRadius: 10,
                    height: 44,
                    fontSize: 14,
                    background: hasWarnings 
                      ? 'linear-gradient(135deg, #faad14 0%, #fa8c16 100%)' 
                      : 'linear-gradient(135deg, #52c41a 0%, #389e0d 100%)',
                    border: 'none',
                  }}
                >
                  {hasWarnings ? '购买有风险' : '添加到购物车'}
                </Button>
              )}
              <Button
                type="default"
                icon={<SwapOutlined />}
                onClick={handleAddCompare}
                style={{
                  flex: 1,
                  borderRadius: 10,
                  height: 44,
                  fontSize: 14,
                }}
              >
                加入对比
              </Button>
              <Button
                icon={<RobotOutlined />}
                onClick={handleAiAnalysis}
                loading={aiLoading}
                style={{
                  flex: 1,
                  borderRadius: 10,
                  height: 44,
                  fontSize: 14,
                }}
              >
                AI营养解读
              </Button>
            </div>
          </Card>
        </Col>

        {/* 右侧：营养成分和AI分析 */}
        <Col xs={24} md={14}>
          <Card
            title={
              <span style={{ fontSize: 16, fontWeight: 600 }}>
                📊 营养成分表
              </span>
            }
            style={{
              marginBottom: 16,
              borderRadius: 16,
              border: 'none',
              boxShadow: '0 4px 20px rgba(0,0,0,0.06)',
            }}
          >
            <NutritionTable data={food} />
          </Card>

          {food.description && (
            <Card
              title={
                <span style={{ fontSize: 16, fontWeight: 600 }}>
                  📝 食品描述
                </span>
              }
              style={{
                marginBottom: 16,
                borderRadius: 16,
                border: 'none',
                boxShadow: '0 4px 20px rgba(0,0,0,0.06)',
              }}
            >
              <Paragraph style={{ color: '#666' }}>{food.description}</Paragraph>
            </Card>
          )}

          {aiAnalysis && (
            <Card
              title={
                <span>
                  <RobotOutlined style={{ color: '#1890ff', marginRight: 8, fontSize: 18 }} />
                  <span style={{ fontSize: 16, fontWeight: 600 }}>AI营养解读</span>
                </span>
              }
              style={{
                borderRadius: 16,
                border: 'none',
                boxShadow: '0 4px 20px rgba(0,0,0,0.06)',
                borderLeft: '4px solid #1890ff',
              }}
            >
              <Paragraph style={{ whiteSpace: 'pre-wrap', color: '#555' }}>{aiAnalysis}</Paragraph>
            </Card>
          )}

          {!aiAnalysis && !aiLoading && (
            <Card
              style={{
                textAlign: 'center',
                padding: 32,
                borderRadius: 16,
                border: 'none',
                boxShadow: '0 4px 20px rgba(0,0,0,0.06)',
                background: 'linear-gradient(135deg, #f0f5ff 0%, #f5f0ff 100%)',
              }}
            >
              <RobotOutlined style={{ fontSize: 48, color: '#91a7ff', marginBottom: 16 }} />
              <Paragraph type="secondary">
                点击"AI营养解读"按钮，获取基于大模型的智能营养分析
              </Paragraph>
            </Card>
          )}
        </Col>
      </Row>
    </div>
  );
};

export default FoodDetail;
