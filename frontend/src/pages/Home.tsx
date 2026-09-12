import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Input, Card, Row, Col, Typography, Tag, Spin, message, Badge, Button } from 'antd';
import {
  SearchOutlined,
  FireOutlined,
  HeartOutlined,
  SafetyOutlined,
  ThunderboltOutlined,
  AppleOutlined,
  CoffeeOutlined,
  ShoppingCartOutlined,
  EnvironmentOutlined,
  ReloadOutlined,
} from '@ant-design/icons';
import { semanticSearch, getFoods, getRecommendation } from '../api';
import type { FoodItem } from '../api';
import { isLoggedIn } from '../utils/auth';
import FoodCard from '../components/FoodCard';

const { Search: AntSearch } = Input;
const { Title, Text, Paragraph } = Typography;

const hotCategories = [
  { key: 'low_cal', name: '低卡食品', icon: <FireOutlined />, color: '#ff4d4f', bgColor: 'rgba(255,77,79,0.08)', desc: '热量低于200kcal', query: '低卡路里的食品' },
  { key: 'high_protein', name: '高蛋白食品', icon: <ThunderboltOutlined />, color: '#faad14', bgColor: 'rgba(250,173,20,0.08)', desc: '蛋白质丰富', query: '高蛋白质的食品' },
  { key: 'gluten_free', name: '无麸质食品', icon: <SafetyOutlined />, color: '#52c41a', bgColor: 'rgba(82,196,26,0.08)', desc: '不含麸质成分', query: '无麸质的食品' },
  { key: 'low_fat', name: '低脂食品', icon: <HeartOutlined />, color: '#1890ff', bgColor: 'rgba(24,144,255,0.08)', desc: '脂肪含量低', query: '低脂肪的食品' },
  { key: 'low_sugar', name: '低糖食品', icon: <AppleOutlined />, color: '#722ed1', bgColor: 'rgba(114,46,209,0.08)', desc: '含糖量低', query: '低糖的食品' },
  { key: 'high_fiber', name: '高纤维食品', icon: <EnvironmentOutlined />, color: '#13c2c2', bgColor: 'rgba(19,194,194,0.08)', desc: '膳食纤维丰富', query: '高纤维的食品' },
];

const Home: React.FC = () => {
  const navigate = useNavigate();
  const [searchLoading, setSearchLoading] = useState(false);
  const [recommendFoods, setRecommendFoods] = useState<FoodItem[]>([]);
  const [recommendLoading, setRecommendLoading] = useState(false);
  const [hotFoods, setHotFoods] = useState<FoodItem[]>([]);
  const [hotLoading, setHotLoading] = useState(false);
  const [hotPage, setHotPage] = useState(1);

  const handleSearch = async (value: string) => {
    if (!value.trim()) {
      message.warning('请输入搜索内容');
      return;
    }
    setSearchLoading(true);
    try {
      const res: any = await semanticSearch({ query: value.trim() });
      navigate(`/search?q=${encodeURIComponent(value.trim())}`);
    } catch {
      navigate(`/search?q=${encodeURIComponent(value.trim())}`);
    } finally {
      setSearchLoading(false);
    }
  };

  const loadHotFoods = async (page = 1) => {
    setHotLoading(true);
    try {
      const res: any = await getFoods({ page, page_size: 8 });
      setHotFoods(res.data?.items || res.items || []);
    } catch {
      // ignore
    } finally {
      setHotLoading(false);
    }
  };

  const handleChangeHotFoods = () => {
    const newPage = hotPage + 1;
    setHotPage(newPage);
    loadHotFoods(newPage);
  };

  const loadRecommend = async () => {
    if (!isLoggedIn()) return;
    setRecommendLoading(true);
    try {
      const res: any = await getRecommendation({ count: 4 });
      setRecommendFoods(res.data?.items || res.items || []);
    } catch {
      // ignore
    } finally {
      setRecommendLoading(false);
    }
  };

  React.useEffect(() => {
    loadHotFoods(1);
    loadRecommend();
  }, []);

  return (
    <div>
      {/* 搜索区域 */}
      <div
        style={{
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%)',
          backgroundSize: '400% 400%',
          animation: 'gradientShift 15s ease infinite',
          padding: '80px 20px',
          borderRadius: 20,
          marginBottom: 32,
          textAlign: 'center',
          boxShadow: '0 20px 60px rgba(102,126,234,0.3)',
          position: 'relative',
          overflow: 'hidden',
        }}
      >
        {/* 装饰性背景元素 */}
        <div
          style={{
            position: 'absolute',
            top: '-50%',
            right: '-20%',
            width: '300px',
            height: '300px',
            background: 'radial-gradient(circle, rgba(255,255,255,0.15) 0%, transparent 70%)',
            borderRadius: '50%',
          }}
        />
        <div
          style={{
            position: 'absolute',
            bottom: '-30%',
            left: '-10%',
            width: '200px',
            height: '200px',
            background: 'radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%)',
            borderRadius: '50%',
          }}
        />

        <Title level={2} style={{ color: '#fff', marginBottom: 8, textShadow: '0 2px 10px rgba(0,0,0,0.1)' }}>
          🍎 食品成分智能筛选与导购平台
        </Title>
        <Paragraph style={{ color: 'rgba(255,255,255,0.9)', fontSize: 16, marginBottom: 32 }}>
          基于RAG向量检索与大模型，用自然语言搜索食品，智能推荐健康选择
        </Paragraph>
        <div style={{ maxWidth: 700, margin: '0 auto' }}>
          <AntSearch
            placeholder="试试搜索：低卡高蛋白的零食、无麸质的面包..."
            enterButton={
              <span style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <SearchOutlined />
                智能搜索
              </span>
            }
            size="large"
            loading={searchLoading}
            onSearch={handleSearch}
            style={{ borderRadius: 12, boxShadow: '0 8px 32px rgba(0,0,0,0.2)' }}
          />
        </div>
      </div>

      {/* 热门分类 */}
      <Title level={4} style={{ marginBottom: 16, display: 'flex', alignItems: 'center' }}>
        <Badge dot color="#ff4d4f">
          <FireOutlined style={{ color: '#ff4d4f', marginRight: 8 }} />
        </Badge>
        热门分类
      </Title>
      <Row gutter={[16, 16]} style={{ marginBottom: 32 }}>
        {hotCategories.map((cat) => (
          <Col xs={12} sm={8} md={4} key={cat.key}>
            <Card
              hoverable
              style={{
                textAlign: 'center',
                cursor: 'pointer',
                borderRadius: 12,
                border: 'none',
                boxShadow: '0 4px 16px rgba(0,0,0,0.06)',
                transition: 'all 0.3s ease',
                overflow: 'hidden',
              }}
              onClick={() => navigate(`/search?q=${encodeURIComponent(cat.query)}`)}
              styles={{ body: { padding: '20px 12px' } }}
            >
              <div
                style={{
                  width: 60,
                  height: 60,
                  margin: '0 auto 12px',
                  borderRadius: 16,
                  background: cat.bgColor,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: 28,
                  color: cat.color,
                  transition: 'transform 0.3s ease',
                }}
                className="category-icon"
              >
                {cat.icon}
              </div>
              <Text strong style={{ fontSize: 15 }}>{cat.name}</Text>
              <br />
              <Text type="secondary" style={{ fontSize: 12 }}>{cat.desc}</Text>
            </Card>
          </Col>
        ))}
      </Row>

      {/* 推荐食品 */}
      {isLoggedIn() && recommendFoods.length > 0 && (
        <>
          <Title level={4} style={{ marginBottom: 16, display: 'flex', alignItems: 'center' }}>
            <HeartOutlined style={{ color: '#1890ff', marginRight: 8 }} />
            为你推荐
          </Title>
          <Row gutter={[16, 16]} style={{ marginBottom: 32 }}>
            {recommendFoods.map((food) => (
              <Col xs={24} sm={12} md={6} key={food.id}>
                <FoodCard food={food} />
              </Col>
            ))}
          </Row>
        </>
      )}

      {/* 热门食品 */}
      <div style={{ display: 'flex', alignItems: 'center', marginBottom: 16 }}>
        <Title level={4} style={{ margin: 0, display: 'flex', alignItems: 'center' }}>
          <CoffeeOutlined style={{ color: '#faad14', marginRight: 8 }} />
          热门食品
        </Title>
        <Button
          type="text"
          icon={<ReloadOutlined />}
          onClick={handleChangeHotFoods}
          loading={hotLoading}
          style={{ marginLeft: 16, color: '#1890ff' }}
        >
          换一批
        </Button>
      </div>
      <Spin spinning={hotLoading}>
        <Row gutter={[16, 16]}>
          {hotFoods.length > 0 ? (
            hotFoods.map((food) => (
              <Col xs={24} sm={12} md={6} key={food.id}>
                <FoodCard food={food} />
              </Col>
            ))
          ) : (
            !hotLoading && (
              <Col span={24}>
                <Card
                  style={{
                    textAlign: 'center',
                    padding: '60px 20px',
                    borderRadius: 12,
                    border: 'none',
                    boxShadow: '0 4px 16px rgba(0,0,0,0.06)',
                  }}
                >
                  <ShoppingCartOutlined style={{ fontSize: 48, color: '#d9d9d9', marginBottom: 16 }} />
                  <Text type="secondary">暂无热门食品数据</Text>
                </Card>
              </Col>
            )
          )}
        </Row>
      </Spin>

      <style>{`
        @keyframes gradientShift {
          0% { background-position: 0% 50%; }
          50% { background-position: 100% 50%; }
          100% { background-position: 0% 50%; }
        }
        .category-icon:hover {
          transform: scale(1.1);
        }
        .ant-card:hover {
          transform: translateY(-4px);
          box-shadow: 0 12px 32px rgba(0,0,0,0.1) !important;
        }
      `}</style>
    </div>
  );
};

export default Home;
