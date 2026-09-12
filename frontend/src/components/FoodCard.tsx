import React from 'react';
import { Card, Tag, Typography, Tooltip, message, Modal } from 'antd';
import { FireOutlined, ThunderboltOutlined, HeartOutlined, ShoppingCartOutlined, WarningOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import type { FoodItem } from '../api';
import { getCategoryStyle, getStableImageUrl } from '../utils/foodCategoryMap';
import { useUser } from '../contexts/UserContext';
import { checkFoodWarnings } from '../utils/healthCheck';

const { Text, Paragraph } = Typography;

interface FoodCardProps {
  food: FoodItem;
}

const tagColorMap: Record<string, string> = {
  '高蛋白': 'green',
  '低脂': 'blue',
  '低卡': 'cyan',
  '低糖': 'purple',
  '高纤维': 'orange',
  '无麸质': 'geekblue',
  '低钠': 'magenta',
};

const FoodCard: React.FC<FoodCardProps> = ({ food }) => {
  const navigate = useNavigate();
  const { isAdmin, healthProfile } = useUser();
  const categoryStyle = getCategoryStyle(food.category);
  
  // 检查食品警告（仅普通用户检查）
  const warnings = isAdmin ? [] : checkFoodWarnings(food, healthProfile);
  const hasWarnings = warnings.length > 0;

  const handleAddToCart = () => {
    if (hasWarnings) {
      // 显示警告对话框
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

  return (
    <Card
      hoverable
      style={{
        height: '100%',
        borderRadius: 16,
        border: 'none',
        boxShadow: '0 4px 20px rgba(0,0,0,0.06)',
        transition: 'all 0.4s cubic-bezier(0.16, 1, 0.3, 1)',
        overflow: 'hidden',
      }}
      onClick={() => navigate(`/food/${food.id}`)}
      styles={{
        body: { padding: '16px' },
      }}
    >
      <div
        style={{
          position: 'relative',
          height: 180,
          borderRadius: 12,
          marginBottom: 16,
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
            src={getStableImageUrl(food.name, food.brand, 400, 400)}
            alt={food.name}
            style={{
              width: '100%',
              height: '100%',
              objectFit: 'cover',
            }}
          />
        )}

        {food.brand && (
          <div
            style={{
              position: 'absolute',
              bottom: 12,
              right: 12,
              background: 'rgba(0,0,0,0.6)',
              backdropFilter: 'blur(4px)',
              borderRadius: 6,
              padding: '2px 10px',
            }}
          >
            <Text style={{ fontSize: 12, color: '#fff' }}>{food.brand}</Text>
          </div>
        )}

        <div
          style={{
            position: 'absolute',
            top: 12,
            right: 12,
            width: 36,
            height: 36,
            background: 'rgba(255,255,255,0.9)',
            borderRadius: '50%',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontSize: 18,
            boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
          }}
        >
          {categoryStyle.emoji}
        </div>
      </div>

      <div style={{ marginBottom: 8 }}>
        <Text strong style={{ fontSize: 16, color: '#1f1f1f' }}>
          {food.name}
        </Text>
        {food.price && food.price > 0 && (
          <Text style={{ marginLeft: 8, color: '#ff4d4f', fontWeight: 'bold', fontSize: 16 }}>
            {'\u00A5'}{food.price.toFixed(2)}
          </Text>
        )}
      </div>

      {food.category && (
        <div style={{ marginBottom: 10, display: 'flex', gap: 4, flexWrap: 'wrap' }}>
          <Tag
            style={{
              borderRadius: 6,
              border: 'none',
              background: `${categoryStyle.textColor}15`,
              color: categoryStyle.textColor,
              fontWeight: 500,
            }}
          >
            {food.category}
          </Tag>
          {hasWarnings && warnings.slice(0, 2).map((warning, index) => (
            <Tag
              key={`warning-${index}`}
              color={warning.type === 'allergen' ? 'red' : 'orange'}
              style={{
                borderRadius: 6,
                fontSize: 11,
                display: 'flex',
                alignItems: 'center',
                gap: 2,
              }}
            >
              <WarningOutlined /> {warning.type === 'allergen' ? '过敏原' : '忌口'}
            </Tag>
          ))}
        </div>
      )}

      <div style={{ display: 'flex', gap: 12, marginBottom: 12, flexWrap: 'wrap' }}>
        <Tooltip title="热量">
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 4,
              background: '#fff2f0',
              padding: '4px 10px',
              borderRadius: 8,
            }}
          >
            <FireOutlined style={{ color: '#ff4d4f', fontSize: 14 }} />
            <Text style={{ fontSize: 13, color: '#8c8c8c' }}>
              {food.calories ?? '-'} <span style={{ fontSize: 11 }}>kcal</span>
            </Text>
          </div>
        </Tooltip>
        <Tooltip title="蛋白质">
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 4,
              background: '#fffbe6',
              padding: '4px 10px',
              borderRadius: 8,
            }}
          >
            <ThunderboltOutlined style={{ color: '#faad14', fontSize: 14 }} />
            <Text style={{ fontSize: 13, color: '#8c8c8c' }}>
              {food.protein ?? '-'}<span style={{ fontSize: 11 }}>g</span>
            </Text>
          </div>
        </Tooltip>
        {food.fat && food.fat > 0 && (
          <Tooltip title="脂肪">
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 4,
                background: '#e6f7ff',
                padding: '4px 10px',
                borderRadius: 8,
              }}
            >
              <HeartOutlined style={{ color: '#1890ff', fontSize: 14 }} />
              <Text style={{ fontSize: 13, color: '#8c8c8c' }}>
                {food.fat}<span style={{ fontSize: 11 }}>g</span>
              </Text>
            </div>
          </Tooltip>
        )}
      </div>

      {food.health_tags && food.health_tags.length > 0 && (
        <div style={{ marginTop: 4 }}>
          {food.health_tags.map((tag) => (
            <Tag
              key={tag}
              color={tagColorMap[tag] || 'default'}
              style={{
                marginBottom: 4,
                borderRadius: 4,
                fontSize: 11,
                padding: '2px 8px',
              }}
            >
              {tag}
            </Tag>
          ))}
        </div>
      )}

      {!isAdmin && (
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            gap: 6,
            background: hasWarnings 
              ? 'linear-gradient(135deg, #faad14 0%, #fa8c16 100%)' 
              : 'linear-gradient(135deg, #52c41a 0%, #389e0d 100%)',
            color: '#fff',
            borderRadius: 8,
            padding: '8px 16px',
            fontSize: 13,
            fontWeight: 500,
            cursor: 'pointer',
            transition: 'all 0.2s ease',
            marginTop: 12,
          }}
          onClick={handleAddToCart}
          onMouseEnter={(e) => {
            e.currentTarget.style.transform = 'scale(1.02)';
            e.currentTarget.style.boxShadow = '0 4px 12px rgba(82, 196, 26, 0.4)';
          }}
          onMouseLeave={(e) => {
            e.currentTarget.style.transform = 'scale(1)';
            e.currentTarget.style.boxShadow = 'none';
          }}
        >
          <ShoppingCartOutlined style={{ fontSize: 14 }} />
          添加到购物车
        </div>
      )}
    </Card>
  );
};

export default FoodCard;
