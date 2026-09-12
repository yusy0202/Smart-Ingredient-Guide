/**
 * 食品类别映射配置
 * 为每个食品类别提供对应的emoji和渐变背景色
 */

export interface CategoryStyle {
  emoji: string;
  gradient: string;
  bgColor: string;
  textColor: string;
}

export const FOOD_CATEGORY_MAP: Record<string, CategoryStyle> = {
  '乳制品': {
    emoji: '🥛',
    gradient: 'linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%)',
    bgColor: '#fff5f0',
    textColor: '#fa8c16',
  },
  '面包烘焙': {
    emoji: '🍞',
    gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
    bgColor: '#fff0f6',
    textColor: '#eb2f96',
  },
  '饼干零食': {
    emoji: '🍪',
    gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
    bgColor: '#e6f7ff',
    textColor: '#1890ff',
  },
  '方便食品': {
    emoji: '🍜',
    gradient: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
    bgColor: '#f6ffed',
    textColor: '#52c41a',
  },
  '坚果干果': {
    emoji: '🥜',
    gradient: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)',
    bgColor: '#fffbe6',
    textColor: '#faad14',
  },
  '谷物麦片': {
    emoji: '🌾',
    gradient: 'linear-gradient(135deg, #a8edea 0%, #fed6e3 100%)',
    bgColor: '#e6fffb',
    textColor: '#13c2c2',
  },
  '肉类禽蛋': {
    emoji: '🥩',
    gradient: 'linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%)',
    bgColor: '#fff1f0',
    textColor: '#ff4d4f',
  },
  '水产海鲜': {
    emoji: '🦐',
    gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    bgColor: '#f5f0ff',
    textColor: '#722ed1',
  },
  '豆制品': {
    emoji: '🫘',
    gradient: 'linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%)',
    bgColor: '#fff5f0',
    textColor: '#fa8c16',
  },
  '运动营养': {
    emoji: '💪',
    gradient: 'linear-gradient(135deg, #ff6e7f 0%, #bfe9ff 100%)',
    bgColor: '#fff0f3',
    textColor: '#eb2f96',
  },
  '饮料': {
    emoji: '🥤',
    gradient: 'linear-gradient(135deg, #cc2b5e 0%, #753a88 100%)',
    bgColor: '#f9f0ff',
    textColor: '#722ed1',
  },
  '水果蔬菜': {
    emoji: '🥦',
    gradient: 'linear-gradient(135deg, #56ab2f 0%, #a8e063 100%)',
    bgColor: '#f6ffed',
    textColor: '#52c41a',
  },
  '调味品': {
    emoji: '🧂',
    gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
    bgColor: '#fff0f6',
    textColor: '#eb2f96',
  },
  '主食杂粮': {
    emoji: '🍚',
    gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
    bgColor: '#e6f7ff',
    textColor: '#1890ff',
  },
};

export const DEFAULT_CATEGORY_STYLE: CategoryStyle = {
  emoji: '🍽️',
  gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
  bgColor: '#f5f5f5',
  textColor: '#666',
};

export const getCategoryStyle = (category: string | undefined): CategoryStyle => {
  if (!category) return DEFAULT_CATEGORY_STYLE;
  return FOOD_CATEGORY_MAP[category] || DEFAULT_CATEGORY_STYLE;
};

/**
 * 根据食品名称和品牌生成相关的图片URL
 * 使用trae图片生成API，基于食品名称生成真实相关的食品图片
 */
export const getStableImageUrl = (foodName: string, brand?: string, width: number = 400, height: number = 400): string => {
  // 根据食品名称构建图片生成prompt
  const prompt = encodeURIComponent(`${foodName}${brand ? ' ' + brand : ''} 食品摄影 高清 白色背景`);
  return `https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=${prompt}&image_size=square_hd`;
};
