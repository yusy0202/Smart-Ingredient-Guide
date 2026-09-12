import request from '../utils/request';

// ========== 通用工具 ==========

/** 过敏原英文编码到中文显示名的映射 */
export const ALLERGEN_CN_MAP: Record<string, string> = {
  milk: '牛奶',
  wheat: '小麦',
  soybeans: '大豆',
  eggs: '鸡蛋',
  fish: '鱼类',
  shellfish: '甲壳类',
  peanuts: '花生',
  tree_nuts: '坚果',
};

/** 过敏原来源说明映射 */
export const ALLERGEN_SOURCE_MAP: Record<string, string> = {
  '牛奶': '可能含有乳制品成分（如牛奶、奶粉、黄油等）',
  '小麦': '可能含有小麦制品（如面粉、酱油、醋等）',
  '大豆': '可能含有大豆制品（如酱油、豆油、豆腐等）',
  '鸡蛋': '可能含有鸡蛋成分',
  '鱼类': '可能含有鱼类成分（如鱼露、鱼油等）',
  '甲壳类': '可能含有甲壳类成分（如虾、蟹等）',
  '花生': '可能含有花生成分',
  '坚果': '可能含有坚果成分（如杏仁、核桃等）',
};

/** 将英文过敏原列表转为中文 */
export const translateAllergens = (allergens?: string[]): string[] => {
  if (!allergens || !Array.isArray(allergens)) return [];
  return allergens.map((a) => ALLERGEN_CN_MAP[a] || a);
};

/** 获取过敏原来源说明 */
export const getAllergenSource = (allergen: string): string => {
  return ALLERGEN_SOURCE_MAP[allergen] || '可能含有该过敏原成分';
};

// ========== 认证相关 ==========

export interface LoginParams {
  account: string;
  password: string;
}

export interface RegisterParams {
  phone?: string;
  email?: string;
  nickname?: string;
  password: string;
}

export const login = (data: LoginParams) => {
  return request.post('/users/login', data);
};

export const register = (data: RegisterParams) => {
  return request.post('/users/register', data);
};

// ========== 用户信息 ==========

export interface UserProfile {
  id: number;
  phone?: string;
  email?: string;
  nickname?: string;
  avatar_url?: string;
  is_active: boolean;
  is_admin: boolean;
  created_at?: string;
  health_profile?: HealthProfile;
}

export interface UpdateProfileParams {
  nickname?: string;
  avatar_url?: string;
  phone?: string;
  email?: string;
}

export const getProfile = () => {
  return request.get('/users/profile');
};

export const updateProfile = (data: UpdateProfileParams) => {
  return request.put('/users/profile', data);
};

// ========== 健康档案 ==========

export interface HealthProfile {
  id?: number;
  user_id?: number;
  height?: number;
  weight?: number;
  diet_preference?: string;
  aversions?: string[];
  allergies?: string[];
  created_at?: string;
  updated_at?: string;
}

export const getHealthProfile = () => {
  return request.get('/users/health-profile');
};

export const updateHealthProfile = (data: HealthProfile) => {
  return request.put('/users/health-profile', data);
};

// ========== 食品相关 ==========

export interface FoodItem {
  id: number;
  name: string;
  brand?: string;
  category?: string;
  image_url?: string;
  buy_url?: string;
  ingredients?: string;
  allergens?: string[];
  description?: string;
  nutrition?: FoodNutrition;
  calories?: number;
  protein?: number;
  fat?: number;
  carbohydrates?: number;
  fiber?: number;
  sugar?: number;
  sodium?: number;
  health_tags?: string[];
  serving_size?: number;
  serving_unit?: string;
  price?: number;
}

export interface FoodNutrition {
  id?: number;
  food_id?: number;
  calories?: number;
  protein?: number;
  fat?: number;
  carbohydrates?: number;
  fiber?: number;
  sugar?: number;
  sodium?: number;
  serving_size?: number;
  serving_unit?: string;
}

export interface FoodListParams {
  page?: number;
  page_size?: number;
  category?: string;
  keyword?: string;
}

export const getFoods = (params: FoodListParams) => {
  return request.get('/foods', { params });
};

export const getFoodDetail = (id: number) => {
  return request.get(`/foods/${id}`);
};

export const getCategories = () => {
  return request.get('/foods/categories');
};

// ========== 搜索相关 ==========

export interface SearchParams {
  query: string;
  top_k?: number;
}

export interface FilterSearchParams {
  keyword?: string;
  category?: string;
  calories_min?: number;
  calories_max?: number;
  protein_min?: number;
  protein_max?: number;
  fat_min?: number;
  fat_max?: number;
  carbs_min?: number;
  carbs_max?: number;
  exclude_allergens?: string[];
  page?: number;
  page_size?: number;
}

export const semanticSearch = (data: SearchParams) => {
  return request.post('/search/semantic', data);
};

export const filterSearch = (data: FilterSearchParams) => {
  return request.post('/search/filter', data);
};

// ========== AI 分析 ==========

export interface NutritionAnalysisParams {
  food_id: number;
}

export const getNutritionAnalysis = (data: NutritionAnalysisParams) => {
  return request.post('/ai/nutrition', data);
};

export const getRecommendation = (params?: { count?: number }) => {
  return request.post('/ai/recommend', params || {});
};

// ========== 对比 ==========

export interface CompareParams {
  food_ids: number[];
}

export const compareFoods = (data: CompareParams) => {
  return request.post('/compare', data);
};

// ========== 搜索历史 ==========

export const getSearchHistory = () => {
  return request.get('/users/search-history');
};

export const saveSearchHistory = (keyword: string) => {
  return request.post('/users/search-history', null, { params: { keyword } });
};

// ========== 订单相关 ==========

export interface OrderItem {
  food_id: number;
  quantity: number;
}

export interface OrderCreateParams {
  items: OrderItem[];
  receiver_name: string;
  receiver_phone: string;
  receiver_address: string;
  remark?: string;
}

export interface Order {
  id: number;
  order_no: string;
  user_id: number;
  total_price: number;
  status: string;
  receiver_name: string;
  receiver_phone: string;
  receiver_address: string;
  remark?: string;
  items: OrderItemDetail[];
  created_at: string;
  updated_at: string;
}

export interface OrderItemDetail {
  id: number;
  order_id: number;
  food_id: number;
  food_name: string;
  food_brand: string;
  quantity: number;
  unit_price: number;
}

export const createOrder = (data: OrderCreateParams) => {
  return request.post('/orders/', data);
};

export const getOrders = (params?: { status?: string }) => {
  return request.get('/orders/', { params });
};
