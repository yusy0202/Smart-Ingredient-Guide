import type { FoodItem, HealthProfile } from '../api';

export interface FoodWarning {
  type: 'allergen' | 'aversion';
  message: string;
}

/**
 * 检查食品是否含有用户的过敏原或忌口食材
 * @param food 食品对象
 * @param profile 用户健康档案
 * @returns 警告信息列表
 */
export const checkFoodWarnings = (food: FoodItem, profile?: HealthProfile | null): FoodWarning[] => {
  const warnings: FoodWarning[] = [];
  
  if (!profile) return warnings;
  
  // 检查过敏原
  if (profile.allergies && profile.allergies.length > 0 && food.allergens) {
    const userAllergies = profile.allergies;
    const foodAllergens = food.allergens;
    
    for (const allergen of userAllergies) {
      if (foodAllergens.includes(allergen)) {
        warnings.push({
          type: 'allergen',
          message: `含有您的过敏原: ${allergen}`
        });
      }
    }
  }
  
  // 检查忌口食材
  if (profile.aversions && profile.aversions.length > 0 && food.ingredients) {
    const userAversions = profile.aversions;
    const ingredientsText = food.ingredients.toLowerCase();
    
    for (const aversion of userAversions) {
      if (ingredientsText.includes(aversion.toLowerCase())) {
        warnings.push({
          type: 'aversion',
          message: `含有您忌口的食材: ${aversion}`
        });
      }
    }
  }
  
  return warnings;
};

/**
 * 从本地存储获取用户健康档案
 */
export const getStoredHealthProfile = (): HealthProfile | null => {
  try {
    const profile = localStorage.getItem('health_profile');
    if (profile) {
      return JSON.parse(profile);
    }
  } catch {
    // ignore
  }
  return null;
};

/**
 * 保存用户健康档案到本地存储
 */
export const saveHealthProfile = (profile: HealthProfile): void => {
  localStorage.setItem('health_profile', JSON.stringify(profile));
};
