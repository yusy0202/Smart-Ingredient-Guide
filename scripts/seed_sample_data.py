"""
内置示例数据种子脚本（不依赖USDA API）
创建约100条中文食品示例数据，包含常见中国食品和进口食品
直接插入MySQL数据库，向量化并存入Chroma，同时创建测试用户
"""

import os
import sys
import logging

from tqdm import tqdm
from dotenv import load_dotenv

# 将项目 backend 目录加入路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

# 加载 .env 文件
load_dotenv(os.path.join(os.path.dirname(__file__), "..", "backend", ".env"))

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


# ===== 中文食品示例数据 =====
SAMPLE_FOODS = [
    # --- 乳制品 ---
    {
        "name": "纯牛奶",
        "brand": "伊利",
        "category": "乳制品","ingredients": "生牛乳",
        "allergens": ["牛奶"],
        "price": 5.5,
        "nutrients": {"calories": 54, "protein": 3.0, "fat": 3.2, "carbohydrates": 4.8, "fiber": 0, "sugar": 4.8, "sodium": 37},
        "serving_size": 100, "serving_unit": "ml",
    },
    {
        "name": "脱脂牛奶",
        "brand": "蒙牛",
        "category": "乳制品",
        "ingredients": "生牛乳（脱脂）",
        "allergens": ["牛奶"],
        "price": 6.0,
        "nutrients": {"calories": 34, "protein": 3.4, "fat": 0.1, "carbohydrates": 5.0, "fiber": 0, "sugar": 5.0, "sodium": 42},
        "serving_size": 100, "serving_unit": "ml",
    },
    {
        "name": "原味酸奶",
        "brand": "光明",
        "category": "乳制品",
        "ingredients": "生牛乳、白砂糖、保加利亚乳杆菌、嗜热链球菌",
        "allergens": ["牛奶"],
        "price": 8.0,
        "nutrients": {"calories": 72, "protein": 2.5, "fat": 2.7, "carbohydrates": 9.3, "fiber": 0, "sugar": 8.5, "sodium": 47},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "低脂酸奶",
        "brand": "安慕希",
        "category": "乳制品",
        "ingredients": "生牛乳、白砂糖、乳清蛋白粉、嗜热链球菌、保加利亚乳杆菌",
        "allergens": ["牛奶"],
        "price": 12.0,
        "nutrients": {"calories": 88, "protein": 3.1, "fat": 1.5, "carbohydrates": 14.0, "fiber": 0, "sugar": 12.0, "sodium": 55},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "希腊酸奶",
        "brand": "安慕希",
        "category": "乳制品",
        "ingredients": "生牛乳、白砂糖、乳清蛋白粉、益生菌",
        "allergens": ["牛奶"],
        "price": 15.0,
        "nutrients": {"calories": 97, "protein": 4.5, "fat": 3.5, "carbohydrates": 12.5, "fiber": 0, "sugar": 10.0, "sodium": 50},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "儿童成长牛奶",
        "brand": "伊利QQ星",
        "category": "乳制品",
        "ingredients": "生牛乳、白砂糖、维生素A、维生素D、DHA藻油、益生元",
        "allergens": ["牛奶"],
        "price": 6.5,
        "nutrients": {"calories": 65, "protein": 2.9, "fat": 2.8, "carbohydrates": 7.8, "fiber": 0, "sugar": 7.0, "sodium": 40},
        "serving_size": 100, "serving_unit": "ml",
    },
    # --- 面包/烘焙 ---
    {
        "name": "全麦面包",
        "brand": "桃李",
        "category": "面包烘焙","ingredients": "全麦粉、水、白砂糖、酵母、食用盐、黄油",
        "allergens": ["小麦", "牛奶"],
        "price": 12.8,
        "nutrients": {"calories": 246, "protein": 8.5, "fat": 3.5, "carbohydrates": 46.0, "fiber": 6.0, "sugar": 5.0, "sodium": 380},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "白吐司面包",
        "brand": "曼可顿",
        "category": "面包烘焙",
        "ingredients": "小麦粉、水、白砂糖、酵母、食用盐、大豆油、奶粉",
        "allergens": ["小麦", "牛奶", "大豆"],
        "price": 10.0,
        "nutrients": {"calories": 265, "protein": 7.5, "fat": 3.2, "carbohydrates": 50.0, "fiber": 2.0, "sugar": 6.0, "sodium": 420},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "法式可颂",
        "brand": "巴黎贝甜",
        "category": "面包烘焙",
        "ingredients": "小麦粉、黄油、水、白砂糖、酵母、食用盐、鸡蛋、奶粉",
        "allergens": ["小麦", "牛奶", "鸡蛋"],
        "price": 18.0,
        "nutrients": {"calories": 406, "protein": 8.0, "fat": 21.0, "carbohydrates": 47.0, "fiber": 1.5, "sugar": 8.0, "sodium": 460},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "杂粮面包",
        "brand": "原麦山丘",
        "category": "面包烘焙",
        "ingredients": "小麦粉、燕麦、黑麦粉、葵花籽、亚麻籽、水、酵母、食用盐",
        "allergens": ["小麦"],
        "price": 15.0,
        "nutrients": {"calories": 230, "protein": 9.0, "fat": 4.5, "carbohydrates": 40.0, "fiber": 7.5, "sugar": 3.0, "sodium": 350},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "抹茶红豆面包",
        "brand": "味多美",
        "category": "面包烘焙",
        "ingredients": "小麦粉、水、抹茶粉、红豆沙、白砂糖、黄油、酵母、食用盐",
        "allergens": ["小麦", "牛奶"],
        "price": 16.0,
        "nutrients": {"calories": 278, "protein": 7.0, "fat": 5.5, "carbohydrates": 50.0, "fiber": 2.5, "sugar": 12.0, "sodium": 320},
        "serving_size": 100, "serving_unit": "g",
    },
    # --- 饼干/零食 ---
    {
        "name": "苏打饼干",
        "brand": "太平",
        "category": "饼干零食",
        "ingredients": "小麦粉、棕榈油、白砂糖、食用盐、酵母、小苏打",
        "allergens": ["小麦"],
        "price": 8.5,
        "nutrients": {"calories": 440, "protein": 7.5, "fat": 14.0, "carbohydrates": 72.0, "fiber": 2.0, "sugar": 10.0, "sodium": 580},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "全麦消化饼干",
        "brand": "麦维他",
        "category": "饼干零食",
        "ingredients": "全麦粉、植物油、白砂糖、葡萄糖浆、食用盐、碳酸氢钠",
        "allergens": ["小麦"],
        "price": 15.0,
        "nutrients": {"calories": 425, "protein": 9.0, "fat": 12.5, "carbohydrates": 70.0, "fiber": 5.5, "sugar": 16.0, "sodium": 520},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "奥利奥夹心饼干",
        "brand": "亿滋",
        "category": "饼干零食",
        "ingredients": "小麦粉、白砂糖、植物油、可可粉、葡萄糖浆、大豆卵磷脂、食用盐、膨松剂",
        "allergens": ["小麦", "大豆"],
        "price": 12.0,
        "nutrients": {"calories": 480, "protein": 5.0, "fat": 20.0, "carbohydrates": 72.0, "fiber": 1.5, "sugar": 36.0, "sodium": 450},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "曲奇饼干",
        "brand": "蓝罐",
        "category": "饼干零食",
        "ingredients": "小麦粉、黄油、白砂糖、椰子、鸡蛋、食用盐、膨松剂",
        "allergens": ["小麦", "牛奶", "鸡蛋", "坚果"],
        "price": 35.0,
        "nutrients": {"calories": 505, "protein": 6.5, "fat": 25.0, "carbohydrates": 65.0, "fiber": 1.5, "sugar": 28.0, "sodium": 380},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "原味薯片",
        "brand": "乐事",
        "category": "饼干零食","ingredients": "马铃薯、植物油、食用盐",
        "allergens": [],
        "price": 9.9,
        "nutrients": {"calories": 536, "protein": 6.0, "fat": 35.0, "carbohydrates": 52.0, "fiber": 3.5, "sugar": 0.5, "sodium": 560},
        "serving_size": 100, "serving_unit": "g",
    },
    # --- 方便面/面食 ---
    {
        "name": "红烧牛肉方便面",
        "brand": "康师傅",
        "category": "方便食品",
        "ingredients": "面饼（小麦粉、棕榈油、食用盐）、调味包（牛肉提取物、酱油粉、辣椒粉、香辛料）、蔬菜包（脱水蔬菜）",
        "allergens": ["小麦", "大豆"],
        "price": 5.5,
        "nutrients": {"calories": 472, "protein": 9.5, "fat": 22.0, "carbohydrates": 60.0, "fiber": 1.5, "sugar": 2.0, "sodium": 1800},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "老坛酸菜方便面",
        "brand": "统一",
        "category": "方便食品",
        "ingredients": "面饼（小麦粉、棕榈油、食用盐）、酸菜包、调味包、蔬菜包",
        "allergens": ["小麦", "大豆"],
        "price": 5.0,
        "nutrients": {"calories": 458, "protein": 8.5, "fat": 20.0, "carbohydrates": 62.0, "fiber": 2.0, "sugar": 1.5, "sodium": 2000},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "非油炸荞麦面",
        "brand": "今麦郎",
        "category": "方便食品",
        "ingredients": "荞麦粉、小麦粉、水、食用盐",
        "allergens": ["小麦"],
        "price": 8.0,
        "nutrients": {"calories": 340, "protein": 11.0, "fat": 2.5, "carbohydrates": 68.0, "fiber": 4.0, "sugar": 1.0, "sodium": 450},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "意大利面",
        "brand": "公鸡牌",
        "category": "方便食品",
        "ingredients": "硬质小麦粉、水",
        "allergens": ["小麦"],
        "price": 25.0,
        "nutrients": {"calories": 350, "protein": 12.5, "fat": 1.5, "carbohydrates": 72.0, "fiber": 3.0, "sugar": 2.0, "sodium": 5},
        "serving_size": 100, "serving_unit": "g",
    },
    # --- 坚果/干果 ---
    {
        "name": "每日坚果混合装",
        "brand": "沃隆",
        "category": "坚果干果",
        "ingredients": "核桃仁、腰果仁、扁桃仁、蔓越莓干、蓝莓干、葡萄干",
        "allergens": ["坚果", "花生"],
        "price": 35.0,
        "nutrients": {"calories": 580, "protein": 16.0, "fat": 42.0, "carbohydrates": 38.0, "fiber": 6.0, "sugar": 18.0, "sodium": 35},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "原味杏仁",
        "brand": "三只松鼠",
        "category": "坚果干果",
        "ingredients": "扁桃仁（杏仁）",
        "allergens": ["坚果"],
        "price": 28.0,
        "nutrients": {"calories": 578, "protein": 21.0, "fat": 49.0, "carbohydrates": 20.0, "fiber": 11.0, "sugar": 4.0, "sodium": 10},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "盐焗腰果",
        "brand": "百草味",
        "category": "坚果干果",
        "ingredients": "腰果仁、食用盐",
        "allergens": ["坚果"],
        "price": 32.0,
        "nutrients": {"calories": 559, "protein": 17.0, "fat": 44.0, "carbohydrates": 30.0, "fiber": 3.5, "sugar": 5.0, "sodium": 280},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "原味核桃仁",
        "brand": "楼兰蜜语",
        "category": "坚果干果",
        "ingredients": "核桃仁",
        "allergens": ["坚果"],
        "price": 25.0,
        "nutrients": {"calories": 627, "protein": 14.0, "fat": 58.0, "carbohydrates": 19.0, "fiber": 7.0, "sugar": 2.5, "sodium": 5},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "芒果干",
        "brand": "良品铺子",
        "category": "坚果干果",
        "ingredients": "芒果、白砂糖",
        "allergens": [],
        "price": 18.0,
        "nutrients": {"calories": 338, "protein": 2.5, "fat": 1.0, "carbohydrates": 82.0, "fiber": 3.0, "sugar": 70.0, "sodium": 45},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "蔓越莓干",
        "brand": "Ocean Spray",
        "category": "坚果干果",
        "ingredients": "蔓越莓、白砂糖、葵花籽油",
        "allergens": [],
        "price": 22.0,
        "nutrients": {"calories": 340, "protein": 0.5, "fat": 1.5, "carbohydrates": 82.0, "fiber": 4.5, "sugar": 72.0, "sodium": 10},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "原味花生",
        "brand": "洽洽",
        "category": "坚果干果",
        "ingredients": "花生",
        "allergens": ["花生"],
        "price": 15.0,
        "nutrients": {"calories": 563, "protein": 25.0, "fat": 47.0, "carbohydrates": 18.0, "fiber": 8.0, "sugar": 4.0, "sodium": 15},
        "serving_size": 100, "serving_unit": "g",
    },
    # --- 麦片/谷物 ---
    {
        "name": "即食燕麦片",
        "brand": "桂格",
        "category": "谷物麦片","ingredients": "燕麦",
        "allergens": ["小麦"],
        "price": 22.0,
        "nutrients": {"calories": 367, "protein": 13.5, "fat": 6.5, "carbohydrates": 66.0, "fiber": 10.0, "sugar": 1.0, "sodium": 5},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "混合坚果麦片",
        "brand": "家乐氏",
        "category": "谷物麦片",
        "ingredients": "燕麦片、玉米片、葡萄干、扁桃仁、腰果、椰枣、白砂糖、蜂蜜",
        "allergens": ["坚果", "小麦"],
        "price": 35.0,
        "nutrients": {"calories": 395, "protein": 10.0, "fat": 9.0, "carbohydrates": 70.0, "fiber": 6.0, "sugar": 20.0, "sodium": 280},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "水果坚果麦片",
        "brand": "卡尔顿",
        "category": "谷物麦片",
        "ingredients": "燕麦片、葡萄干、扁桃仁、南瓜籽、椰子片、苹果干、蜂蜜、植物油",
        "allergens": ["坚果"],
        "price": 30.0,
        "nutrients": {"calories": 410, "protein": 11.5, "fat": 11.0, "carbohydrates": 68.0, "fiber": 7.0, "sugar": 18.0, "sodium": 120},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "玉米片",
        "brand": "家乐氏",
        "category": "谷物麦片",
        "ingredients": "玉米、白砂糖、大麦芽精、食用盐",
        "allergens": ["小麦"],
        "price": 18.0,
        "nutrients": {"calories": 370, "protein": 7.0, "fat": 0.5, "carbohydrates": 84.0, "fiber": 3.0, "sugar": 8.0, "sodium": 900},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "黑芝麻糊",
        "brand": "南方黑芝麻",
        "category": "谷物麦片",
        "ingredients": "黑芝麻、大米粉、白砂糖、麦芽糊精",
        "allergens": [],
        "price": 15.0,
        "nutrients": {"calories": 400, "protein": 10.0, "fat": 15.0, "carbohydrates": 60.0, "fiber": 5.0, "sugar": 25.0, "sodium": 80},
        "serving_size": 100, "serving_unit": "g",
    },
    # --- 肉类/蛋白质 ---
    {
        "name": "鸡胸肉",
        "brand": "圣农",
        "category": "肉类禽蛋",
        "ingredients": "鸡胸肉",
        "allergens": [],
        "price": 18.0,
        "nutrients": {"calories": 133, "protein": 25.0, "fat": 4.0, "carbohydrates": 0.5, "fiber": 0, "sugar": 0, "sodium": 65},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "即食鸡胸肉",
        "brand": "肌肉小王子",
        "category": "肉类禽蛋",
        "ingredients": "鸡胸肉、食用盐、香辛料",
        "allergens": [],
        "price": 12.0,
        "nutrients": {"calories": 118, "protein": 24.0, "fat": 2.5, "carbohydrates": 1.5, "fiber": 0, "sugar": 0.5, "sodium": 380},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "烟熏三文鱼",
        "brand": "美威",
        "category": "水产海鲜",
        "ingredients": "大西洋鲑鱼、食用盐",
        "allergens": ["鱼类"],
        "price": 45.0,
        "nutrients": {"calories": 185, "protein": 22.0, "fat": 10.5, "carbohydrates": 0, "fiber": 0, "sugar": 0, "sodium": 750},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "水煮虾仁",
        "brand": "国联水产",
        "category": "水产海鲜",
        "ingredients": "南美白虾、食用盐",
        "allergens": ["甲壳类"],
        "price": 35.0,
        "nutrients": {"calories": 87, "protein": 19.0, "fat": 0.5, "carbohydrates": 1.0, "fiber": 0, "sugar": 0.5, "sodium": 220},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "酱牛肉",
        "brand": "月盛斋",
        "category": "肉类禽蛋",
        "ingredients": "牛肉、酱油、白砂糖、食用盐、香辛料",
        "allergens": ["大豆", "小麦"],
        "price": 68.0,
        "nutrients": {"calories": 195, "protein": 28.0, "fat": 7.5, "carbohydrates": 4.5, "fiber": 0, "sugar": 2.0, "sodium": 680},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "五香鸡蛋",
        "brand": "无穷",
        "category": "肉类禽蛋",
        "ingredients": "鸡蛋、酱油、白砂糖、食用盐、香辛料",
        "allergens": ["鸡蛋", "大豆", "小麦"],
        "price": 2.0,
        "nutrients": {"calories": 155, "protein": 12.0, "fat": 10.5, "carbohydrates": 4.0, "fiber": 0, "sugar": 1.5, "sodium": 520},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "烤鸡翅",
        "brand": "正大",
        "category": "肉类禽蛋",
        "ingredients": "鸡翅、酱油、白砂糖、蜂蜜、食用盐、香辛料",
        "allergens": ["大豆", "小麦"],
        "price": 25.0,
        "nutrients": {"calories": 222, "protein": 18.0, "fat": 15.0, "carbohydrates": 4.0, "fiber": 0, "sugar": 2.5, "sodium": 450},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "金枪鱼罐头",
        "brand": "远洋",
        "category": "水产海鲜",
        "ingredients": "金枪鱼、水、食用盐",
        "allergens": ["鱼类"],
        "price": 18.0,
        "nutrients": {"calories": 110, "protein": 24.0, "fat": 1.5, "carbohydrates": 0, "fiber": 0, "sugar": 0, "sodium": 350},
        "serving_size": 100, "serving_unit": "g",
    },
    # --- 豆制品 ---
    {
        "name": "北豆腐",
        "brand": "白玉",
        "category": "豆制品",
        "ingredients": "大豆、水、硫酸钙（凝固剂）",
        "allergens": ["大豆"],
        "price": 3.5,
        "nutrients": {"calories": 73, "protein": 7.0, "fat": 3.5, "carbohydrates": 3.5, "fiber": 0.5, "sugar": 0.5, "sodium": 7},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "内酯豆腐",
        "brand": "白玉",
        "category": "豆制品",
        "ingredients": "大豆、水、葡萄糖酸内酯（凝固剂）",
        "allergens": ["大豆"],
        "price": 4.0,
        "nutrients": {"calories": 49, "protein": 5.0, "fat": 2.0, "carbohydrates": 2.5, "fiber": 0.3, "sugar": 0.5, "sodium": 6},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "原味豆浆",
        "brand": "维维",
        "category": "豆制品",
        "ingredients": "大豆、水、白砂糖",
        "allergens": ["大豆"],
        "price": 4.5,
        "nutrients": {"calories": 33, "protein": 3.0, "fat": 1.5, "carbohydrates": 2.0, "fiber": 0.5, "sugar": 1.0, "sodium": 3},
        "serving_size": 100, "serving_unit": "ml",
    },
    {
        "name": "无糖豆浆",
        "brand": "维他奶",
        "category": "豆制品",
        "ingredients": "大豆、水",
        "allergens": ["大豆"],
        "price": 5.0,
        "nutrients": {"calories": 26, "protein": 3.2, "fat": 1.3, "carbohydrates": 0.8, "fiber": 0.5, "sugar": 0.3, "sodium": 2},
        "serving_size": 100, "serving_unit": "ml",
    },
    {
        "name": "豆腐干",
        "brand": "好巴食",
        "category": "豆制品",
        "ingredients": "大豆、水、酱油、白砂糖、食用盐、香辛料",
        "allergens": ["大豆", "小麦"],
        "price": 8.0,
        "nutrients": {"calories": 140, "protein": 15.0, "fat": 5.0, "carbohydrates": 8.0, "fiber": 1.0, "sugar": 2.0, "sodium": 420},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "腐竹",
        "brand": "当地农产",
        "category": "豆制品",
        "ingredients": "大豆、水",
        "allergens": ["大豆"],
        "price": 12.0,
        "nutrients": {"calories": 461, "protein": 44.0, "fat": 21.0, "carbohydrates": 22.0, "fiber": 1.0, "sugar": 1.5, "sodium": 25},
        "serving_size": 100, "serving_unit": "g",
    },
    # --- 蛋白质棒/运动营养 ---
    {
        "name": "蛋白质棒（巧克力味）",
        "brand": "肌肉科技",
        "category": "运动营养",
        "ingredients": "乳清蛋白粉、牛奶巧克力、大豆脆粒、棕榈油、白砂糖、可可粉",
        "allergens": ["牛奶", "大豆"],
        "price": 25.0,
        "nutrients": {"calories": 355, "protein": 22.0, "fat": 13.0, "carbohydrates": 36.0, "fiber": 4.0, "sugar": 12.0, "sodium": 200},
        "serving_size": 60, "serving_unit": "g",
    },
    {
        "name": "蛋白质棒（花生味）",
        "brand": "Quest",
        "category": "运动营养",
        "ingredients": "乳清蛋白分离物、花生、棕榈仁油、赤藓糖醇、可可脂、食用盐",
        "allergens": ["牛奶", "花生", "坚果"],
        "price": 28.0,
        "nutrients": {"calories": 340, "protein": 21.0, "fat": 12.0, "carbohydrates": 24.0, "fiber": 14.0, "sugar": 1.0, "sodium": 180},
        "serving_size": 60, "serving_unit": "g",
    },
    {
        "name": "乳清蛋白粉（香草味）",
        "brand": "Optimum Nutrition",
        "category": "运动营养",
        "ingredients": "乳清蛋白浓缩物、乳清蛋白分离物、可可粉、天然香草香料、卵磷脂",
        "allergens": ["牛奶", "大豆", "鸡蛋"],
        "price": 398.0,
        "nutrients": {"calories": 380, "protein": 77.0, "fat": 5.0, "carbohydrates": 6.0, "fiber": 0, "sugar": 2.0, "sodium": 200},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "增肌粉",
        "brand": "康比特",
        "category": "运动营养",
        "ingredients": "麦芽糊精、乳清蛋白粉、白砂糖、可可粉、食用盐、维生素预混料",
        "allergens": ["牛奶", "大豆"],
        "price": 298.0,
        "nutrients": {"calories": 390, "protein": 22.0, "fat": 3.0, "carbohydrates": 70.0, "fiber": 0.5, "sugar": 15.0, "sodium": 180},
        "serving_size": 100, "serving_unit": "g",
    },
    # --- 饮料 ---
    {
        "name": "零度可乐",
        "brand": "可口可乐",
        "category": "饮料",
        "ingredients": "碳酸水、焦糖色、阿斯巴甜、苯甲酸钠、咖啡因、食用香精",
        "allergens": [],
        "price": 3.5,
        "nutrients": {"calories": 0.4, "protein": 0, "fat": 0, "carbohydrates": 0, "fiber": 0, "sugar": 0, "sodium": 15},
        "serving_size": 100, "serving_unit": "ml",
    },
    {
        "name": "橙汁",
        "brand": "味全每日C",
        "category": "饮料",
        "ingredients": "鲜榨橙汁",
        "allergens": [],
        "price": 8.0,
        "nutrients": {"calories": 43, "protein": 0.5, "fat": 0, "carbohydrates": 10.0, "fiber": 0.2, "sugar": 9.0, "sodium": 2},
        "serving_size": 100, "serving_unit": "ml",
    },
    {
        "name": "椰子水",
        "brand": "Vita Coco",
        "category": "饮料",
        "ingredients": "椰子水",
        "allergens": ["坚果"],
        "price": 12.0,
        "nutrients": {"calories": 19, "protein": 0.5, "fat": 0.2, "carbohydrates": 4.0, "fiber": 0, "sugar": 3.5, "sodium": 55},
        "serving_size": 100, "serving_unit": "ml",
    },
    {
        "name": "绿茶饮料",
        "brand": "统一绿茶",
        "category": "饮料",
        "ingredients": "水、白砂糖、绿茶茶叶、维生素C",
        "allergens": [],
        "price": 3.0,
        "nutrients": {"calories": 28, "protein": 0, "fat": 0, "carbohydrates": 7.0, "fiber": 0, "sugar": 6.5, "sodium": 8},
        "serving_size": 100, "serving_unit": "ml",
    },
    {
        "name": "运动饮料",
        "brand": "脉动",
        "category": "饮料",
        "ingredients": "水、白砂糖、果葡糖浆、柠檬酸、维生素C、维生素B6、食用香精",
        "allergens": [],
        "price": 4.5,
        "nutrients": {"calories": 26, "protein": 0, "fat": 0, "carbohydrates": 6.5, "fiber": 0, "sugar": 6.0, "sodium": 25},
        "serving_size": 100, "serving_unit": "ml",
    },
    # --- 水果/蔬菜 ---
    {
        "name": "苹果",
        "brand": "",
        "category": "水果蔬菜",
        "ingredients": "苹果",
        "allergens": [],
        "price": 5.0,
        "nutrients": {"calories": 52, "protein": 0.3, "fat": 0.2, "carbohydrates": 13.5, "fiber": 2.4, "sugar": 10.4, "sodium": 1},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "香蕉",
        "brand": "",
        "category": "水果蔬菜",
        "ingredients": "香蕉",
        "allergens": [],
        "price": 3.0,
        "nutrients": {"calories": 89, "protein": 1.1, "fat": 0.3, "carbohydrates": 22.0, "fiber": 2.6, "sugar": 12.2, "sodium": 1},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "蓝莓",
        "brand": "",
        "category": "水果蔬菜",
        "ingredients": "蓝莓",
        "allergens": [],
        "price": 25.0,
        "nutrients": {"calories": 57, "protein": 0.7, "fat": 0.3, "carbohydrates": 14.0, "fiber": 2.4, "sugar": 10.0, "sodium": 1},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "牛油果",
        "brand": "",
        "category": "水果蔬菜",
        "ingredients": "牛油果",
        "allergens": [],
        "price": 15.0,
        "nutrients": {"calories": 160, "protein": 2.0, "fat": 14.7, "carbohydrates": 8.5, "fiber": 6.7, "sugar": 0.7, "sodium": 7},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "西兰花",
        "brand": "",
        "category": "水果蔬菜",
        "ingredients": "西兰花",
        "allergens": [],
        "price": 8.0,
        "nutrients": {"calories": 34, "protein": 2.8, "fat": 0.4, "carbohydrates": 6.6, "fiber": 2.6, "sugar": 1.7, "sodium": 33},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "红薯",
        "brand": "",
        "category": "水果蔬菜",
        "ingredients": "红薯",
        "allergens": [],
        "price": 4.0,
        "nutrients": {"calories": 86, "protein": 1.6, "fat": 0.1, "carbohydrates": 20.0, "fiber": 3.0, "sugar": 4.2, "sodium": 55},
        "serving_size": 100, "serving_unit": "g",
    },
    # --- 调味品 ---
    {
        "name": "低脂沙拉酱",
        "brand": "丘比",
        "category": "调味品",
        "ingredients": "植物油、水、白砂糖、食醋、蛋黄、食用盐、芥末",
        "allergens": ["鸡蛋", "大豆"],
        "price": 18.0,
        "nutrients": {"calories": 195, "protein": 1.0, "fat": 16.0, "carbohydrates": 10.0, "fiber": 0, "sugar": 8.0, "sodium": 680},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "酱油",
        "brand": "海天",
        "category": "调味品",
        "ingredients": "水、大豆、小麦粉、白砂糖、食用盐",
        "allergens": ["大豆", "小麦"],
        "price": 12.0,
        "nutrients": {"calories": 63, "protein": 5.0, "fat": 0, "carbohydrates": 7.0, "fiber": 0.5, "sugar": 2.0, "sodium": 5700},
        "serving_size": 100, "serving_unit": "ml",
    },
    {
        "name": "芝麻酱",
        "brand": "王致和",
        "category": "调味品",
        "ingredients": "芝麻",
        "allergens": [],
        "price": 15.0,
        "nutrients": {"calories": 618, "protein": 19.0, "fat": 52.0, "carbohydrates": 22.0, "fiber": 6.0, "sugar": 3.0, "sodium": 25},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "橄榄油",
        "brand": "贝蒂斯",
        "category": "调味品",
        "ingredients": "特级初榨橄榄油",
        "allergens": [],
        "price": 88.0,
        "nutrients": {"calories": 899, "protein": 0, "fat": 99.9, "carbohydrates": 0, "fiber": 0, "sugar": 0, "sodium": 0},
        "serving_size": 100, "serving_unit": "ml",
    },
    {
        "name": "花生酱",
        "brand": "四季宝",
        "category": "调味品",
        "ingredients": "花生、植物油、白砂糖、食用盐",
        "allergens": ["花生"],
        "price": 25.0,
        "nutrients": {"calories": 592, "protein": 22.0, "fat": 50.0, "carbohydrates": 20.0, "fiber": 5.0, "sugar": 8.0, "sodium": 450},
        "serving_size": 100, "serving_unit": "g",
    },
    # --- 主食/杂粮 ---
    {
        "name": "五常大米",
        "brand": "十月稻田",
        "category": "主食杂粮",
        "ingredients": "粳米",
        "allergens": [],
        "price": 28.0,
        "nutrients": {"calories": 346, "protein": 6.5, "fat": 0.5, "carbohydrates": 78.0, "fiber": 0.5, "sugar": 0, "sodium": 2},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "糙米",
        "brand": "柴火大院",
        "category": "主食杂粮",
        "ingredients": "糙米",
        "allergens": [],
        "price": 25.0,
        "nutrients": {"calories": 348, "protein": 7.5, "fat": 2.0, "carbohydrates": 74.0, "fiber": 3.5, "sugar": 0.5, "sodium": 5},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "小米",
        "brand": "当地农产",
        "category": "主食杂粮",
        "ingredients": "小米",
        "allergens": [],
        "price": 18.0,
        "nutrients": {"calories": 358, "protein": 9.0, "fat": 3.0, "carbohydrates": 74.0, "fiber": 1.6, "sugar": 0.5, "sodium": 4},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "藜麦",
        "brand": "印加曙光",
        "category": "主食杂粮",
        "ingredients": "藜麦",
        "allergens": [],
        "price": 45.0,
        "nutrients": {"calories": 368, "protein": 14.0, "fat": 6.0, "carbohydrates": 64.0, "fiber": 7.0, "sugar": 1.5, "sodium": 5},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "紫薯",
        "brand": "",
        "category": "主食杂粮",
        "ingredients": "紫薯",
        "allergens": [],
        "price": 6.0,
        "nutrients": {"calories": 82, "protein": 1.5, "fat": 0.1, "carbohydrates": 19.0, "fiber": 2.5, "sugar": 3.0, "sodium": 40},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "玉米",
        "brand": "",
        "category": "主食杂粮",
        "ingredients": "甜玉米",
        "allergens": [],
        "price": 4.0,
        "nutrients": {"calories": 86, "protein": 3.3, "fat": 1.4, "carbohydrates": 18.0, "fiber": 2.0, "sugar": 6.0, "sodium": 15},
        "serving_size": 100, "serving_unit": "g",
    },
    # --- 其他常见食品 ---
    {
        "name": "蜂蜜",
        "brand": "百花牌",
        "category": "调味品",
        "ingredients": "蜂蜜",
        "allergens": [],
        "price": 35.0,
        "nutrients": {"calories": 321, "protein": 0.5, "fat": 0, "carbohydrates": 80.0, "fiber": 0, "sugar": 78.0, "sodium": 4},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "黑巧克力（70%可可）",
        "brand": "德芙",
        "category": "饼干零食",
        "ingredients": "可可液块、白砂糖、可可脂、大豆卵磷脂、食用香精",
        "allergens": ["大豆", "牛奶"],
        "price": 35.0,
        "nutrients": {"calories": 546, "protein": 7.5, "fat": 36.0, "carbohydrates": 48.0, "fiber": 7.0, "sugar": 30.0, "sodium": 20},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "牛奶巧克力",
        "brand": "费列罗",
        "category": "饼干零食",
        "ingredients": "牛奶巧克力、榛子、白砂糖、可可脂、植物油、乳清粉",
        "allergens": ["牛奶", "坚果", "大豆"],
        "price": 58.0,
        "nutrients": {"calories": 570, "protein": 8.0, "fat": 36.0, "carbohydrates": 53.0, "fiber": 3.0, "sugar": 42.0, "sodium": 55},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "魔芋丝",
        "brand": "卫龙",
        "category": "方便食品",
        "ingredients": "魔芋粉、水、辣椒、食用油、食用盐、香辛料",
        "allergens": [],
        "price": 6.0,
        "nutrients": {"calories": 75, "protein": 2.0, "fat": 3.0, "carbohydrates": 10.0, "fiber": 4.0, "sugar": 2.0, "sodium": 680},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "海苔",
        "brand": "波力",
        "category": "饼干零食",
        "ingredients": "紫菜、食用油、食用盐、白砂糖",
        "allergens": [],
        "price": 12.0,
        "nutrients": {"calories": 340, "protein": 28.0, "fat": 8.0, "carbohydrates": 38.0, "fiber": 3.0, "sugar": 5.0, "sodium": 800},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "果冻",
        "brand": "喜之郎",
        "category": "饼干零食",
        "ingredients": "水、白砂糖、果葡糖浆、卡拉胶、柠檬酸、食用香精",
        "allergens": [],
        "price": 5.0,
        "nutrients": {"calories": 56, "protein": 0, "fat": 0, "carbohydrates": 14.0, "fiber": 0, "sugar": 12.0, "sodium": 15},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "速冻水饺（猪肉白菜）",
        "brand": "湾仔码头",
        "category": "方便食品",
        "ingredients": "小麦粉、猪肉、白菜、水、酱油、食用盐、香辛料",
        "allergens": ["小麦", "大豆"],
        "price": 25.0,
        "nutrients": {"calories": 215, "protein": 8.0, "fat": 8.5, "carbohydrates": 28.0, "fiber": 1.0, "sugar": 1.5, "sodium": 520},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "速冻汤圆（黑芝麻）",
        "brand": "三全",
        "category": "方便食品",
        "ingredients": "糯米粉、黑芝麻、白砂糖、猪油、水",
        "allergens": [],
        "price": 20.0,
        "nutrients": {"calories": 290, "protein": 5.0, "fat": 10.0, "carbohydrates": 45.0, "fiber": 1.5, "sugar": 18.0, "sodium": 80},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "速溶咖啡",
        "brand": "雀巢",
        "category": "饮料",
        "ingredients": "咖啡豆",
        "allergens": [],
        "price": 68.0,
        "nutrients": {"calories": 2, "protein": 0.1, "fat": 0, "carbohydrates": 0.3, "fiber": 0, "sugar": 0, "sodium": 3},
        "serving_size": 100, "serving_unit": "ml",
    },
    {
        "name": "拿铁咖啡",
        "brand": "星巴克",
        "category": "饮料",
        "ingredients": "浓缩咖啡、牛奶",
        "allergens": ["牛奶"],
        "price": 32.0,
        "nutrients": {"calories": 42, "protein": 2.5, "fat": 1.5, "carbohydrates": 5.0, "fiber": 0, "sugar": 5.0, "sodium": 40},
        "serving_size": 100, "serving_unit": "ml",
    },
    {
        "name": "全脂奶粉",
        "brand": "安佳",
        "category": "乳制品",
        "ingredients": "全脂乳粉",
        "allergens": ["牛奶"],
        "price": 85.0,
        "nutrients": {"calories": 498, "protein": 26.0, "fat": 26.0, "carbohydrates": 38.0, "fiber": 0, "sugar": 38.0, "sodium": 320},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "椰汁",
        "brand": "椰树",
        "category": "饮料",
        "ingredients": "椰子原汁、水、白砂糖",
        "allergens": ["坚果"],
        "price": 8.0,
        "nutrients": {"calories": 51, "protein": 0.5, "fat": 1.5, "carbohydrates": 9.5, "fiber": 0, "sugar": 8.5, "sodium": 18},
        "serving_size": 100, "serving_unit": "ml",
    },
    {
        "name": "红枣",
        "brand": "楼兰红枣",
        "category": "坚果干果",
        "ingredients": "红枣",
        "allergens": [],
        "price": 20.0,
        "nutrients": {"calories": 276, "protein": 3.2, "fat": 0.5, "carbohydrates": 68.0, "fiber": 6.0, "sugar": 55.0, "sodium": 8},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "核桃奶",
        "brand": "六个核桃",
        "category": "饮料",
        "ingredients": "水、核桃仁、白砂糖",
        "allergens": ["坚果"],
        "price": 5.0,
        "nutrients": {"calories": 46, "protein": 0.8, "fat": 1.8, "carbohydrates": 6.5, "fiber": 0, "sugar": 5.5, "sodium": 20},
        "serving_size": 100, "serving_unit": "ml",
    },
    {
        "name": "即食海参",
        "brand": "獐子岛",
        "category": "水产海鲜",
        "ingredients": "海参、水、食用盐",
        "allergens": [],
        "price": 168.0,
        "nutrients": {"calories": 78, "protein": 16.5, "fat": 0.2, "carbohydrates": 1.0, "fiber": 0, "sugar": 0, "sodium": 380},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "素鸡",
        "brand": "鸿光浪金",
        "category": "豆制品",
        "ingredients": "大豆、水、食用油、酱油、食用盐",
        "allergens": ["大豆", "小麦"],
        "price": 9.0,
        "nutrients": {"calories": 153, "protein": 13.0, "fat": 7.5, "carbohydrates": 7.5, "fiber": 0.5, "sugar": 1.0, "sodium": 520},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "柠檬",
        "brand": "",
        "category": "水果蔬菜",
        "ingredients": "柠檬",
        "allergens": [],
        "price": 4.0,
        "nutrients": {"calories": 29, "protein": 1.1, "fat": 0.3, "carbohydrates": 9.3, "fiber": 2.8, "sugar": 2.5, "sodium": 2},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "西芹",
        "brand": "",
        "category": "水果蔬菜",
        "ingredients": "西芹",
        "allergens": [],
        "price": 5.0,
        "nutrients": {"calories": 16, "protein": 0.7, "fat": 0.2, "carbohydrates": 2.9, "fiber": 1.6, "sugar": 1.3, "sodium": 80},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "鸡蛋",
        "brand": "正大",
        "category": "肉类禽蛋",
        "ingredients": "鸡蛋",
        "allergens": ["鸡蛋"],
        "price": 1.5,
        "nutrients": {"calories": 144, "protein": 13.3, "fat": 8.8, "carbohydrates": 2.8, "fiber": 0, "sugar": 1.5, "sodium": 131},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "咸鸭蛋",
        "brand": "高邮",
        "category": "肉类禽蛋",
        "ingredients": "鸭蛋、食用盐、水",
        "allergens": ["鸡蛋"],
        "price": 3.0,
        "nutrients": {"calories": 190, "protein": 12.0, "fat": 12.5, "carbohydrates": 4.0, "fiber": 0, "sugar": 1.0, "sodium": 2100},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "猪肉脯",
        "brand": "靖江",
        "category": "肉类禽蛋",
        "ingredients": "猪后腿肉、白砂糖、酱油、鱼露、食用盐、香辛料",
        "allergens": ["大豆", "小麦", "鱼类"],
        "price": 45.0,
        "nutrients": {"calories": 340, "protein": 28.0, "fat": 12.0, "carbohydrates": 28.0, "fiber": 0, "sugar": 20.0, "sodium": 850},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "豆奶",
        "brand": "豆本豆",
        "category": "豆制品",
        "ingredients": "大豆、水、白砂糖",
        "allergens": ["大豆"],
        "price": 4.0,
        "nutrients": {"calories": 37, "protein": 2.5, "fat": 1.2, "carbohydrates": 4.0, "fiber": 0.3, "sugar": 3.0, "sodium": 5},
        "serving_size": 100, "serving_unit": "ml",
    },
    {
        "name": "藕粉",
        "brand": "天堂",
        "category": "谷物麦片",
        "ingredients": "藕粉、白砂糖、桂花",
        "allergens": [],
        "price": 20.0,
        "nutrients": {"calories": 372, "protein": 0.5, "fat": 0, "carbohydrates": 92.0, "fiber": 0.2, "sugar": 5.0, "sodium": 8},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "酸奶溶豆",
        "brand": "伊威",
        "category": "饼干零食",
        "ingredients": "酸奶粉、白砂糖、淀粉、果浆",
        "allergens": ["牛奶"],
        "price": 35.0,
        "nutrients": {"calories": 385, "protein": 6.0, "fat": 2.5, "carbohydrates": 82.0, "fiber": 0, "sugar": 55.0, "sodium": 80},
        "serving_size": 100, "serving_unit": "g",
    },
    {
        "name": "核桃油",
        "brand": "秋田满满",
        "category": "调味品",
        "ingredients": "核桃仁",
        "allergens": ["坚果"],
        "price": 128.0,
        "nutrients": {"calories": 899, "protein": 0, "fat": 99.9, "carbohydrates": 0, "fiber": 0, "sugar": 0, "sodium": 0},
        "serving_size": 100, "serving_unit": "ml",
    },
    {
        "name": "低脂鸡胸肉肠",
        "brand": "雨润",
        "category": "肉类禽蛋",
        "ingredients": "鸡胸肉、水、食用盐、淀粉、香辛料",
        "allergens": [],
        "price": 18.0,
        "nutrients": {"calories": 105, "protein": 14.0, "fat": 3.5, "carbohydrates": 5.0, "fiber": 0, "sugar": 1.0, "sodium": 550},
        "serving_size": 100, "serving_unit": "g",
    },
]


def build_food_text(food_data: dict) -> str:
    """
    生成食品的文本描述，用于向量化
    拼接名称+品牌+分类+配料+营养信息
    :param food_data: 食品数据字典
    :return: 文本描述字符串
    """
    parts = []

    name = food_data.get("name", "")
    if name:
        parts.append(f"食品名称: {name}")

    brand = food_data.get("brand", "")
    if brand:
        parts.append(f"品牌: {brand}")

    category = food_data.get("category", "")
    if category:
        parts.append(f"分类: {category}")

    ingredients = food_data.get("ingredients", "")
    if ingredients:
        parts.append(f"配料: {ingredients}")

    allergens = food_data.get("allergens", [])
    if allergens:
        parts.append(f"过敏原: {', '.join(allergens)}")

    nutrients = food_data.get("nutrients", {})
    nutrition_parts = []
    if nutrients.get("calories") is not None:
        nutrition_parts.append(f"热量{nutrients['calories']}kcal")
    if nutrients.get("protein") is not None:
        nutrition_parts.append(f"蛋白质{nutrients['protein']}g")
    if nutrients.get("fat") is not None:
        nutrition_parts.append(f"脂肪{nutrients['fat']}g")
    if nutrients.get("carbohydrates") is not None:
        nutrition_parts.append(f"碳水化合物{nutrients['carbohydrates']}g")
    if nutrients.get("fiber") is not None:
        nutrition_parts.append(f"膳食纤维{nutrients['fiber']}g")
    if nutrients.get("sugar") is not None:
        nutrition_parts.append(f"糖{nutrients['sugar']}g")
    if nutrients.get("sodium") is not None:
        nutrition_parts.append(f"钠{nutrients['sodium']}mg")
    if nutrition_parts:
        parts.append(f"营养成分: {', '.join(nutrition_parts)}")

    return " | ".join(parts)


def init_database():
    """初始化数据库：创建所有表"""
    from app.database import engine, Base
    from app.models import User, UserHealthProfile, Food, FoodNutrition

    logger.info("正在创建数据库表...")
    Base.metadata.create_all(bind=engine)
    logger.info("数据库表创建完成")


def create_test_user():
    """
    创建测试用户和管理员用户
    phone: 13800138000, password: 123456
    管理员: phone: 13900139000, password: admin123
    """
    from app.database import SessionLocal
    from app.models import User
    from passlib.context import CryptContext

    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    with SessionLocal() as session:
        # 创建普通测试用户
        existing = session.query(User).filter(User.phone == "13800138000").first()
        if not existing:
            test_user = User(
                phone="13800138000",
                nickname="测试用户",
                password_hash=pwd_context.hash("123456"),
                is_active=True,
                is_admin=False,
            )
            session.add(test_user)
            logger.info("测试用户创建成功 (phone: 13800138000, password: 123456)")
        else:
            logger.info("测试用户已存在，跳过创建")

        # 创建管理员用户
        admin_existing = session.query(User).filter(User.phone == "13900139000").first()
        if not admin_existing:
            admin_user = User(
                phone="13900139000",
                nickname="管理员",
                password_hash=pwd_context.hash("admin123"),
                is_active=True,
                is_admin=True,
            )
            session.add(admin_user)
            logger.info("管理员用户创建成功 (phone: 13900139000, password: admin123)")
        else:
            logger.info("管理员用户已存在，跳过创建")

        session.commit()


def seed_sample_foods() -> list[tuple[int, str]]:
    """
    将示例食品数据插入数据库
    :return: [(food_id, text_description), ...] 列表
    """
    from app.database import SessionLocal
    from app.models import Food, FoodNutrition

    results = []

    with SessionLocal() as session:
        for food_data in tqdm(SAMPLE_FOODS, desc="插入示例食品数据"):
            # 生成文本描述
            text = build_food_text(food_data)

            # 检查是否已存在（按名称+品牌去重）
            existing = session.query(Food).filter(
                Food.name == food_data.get("name", ""),
                Food.brand == (food_data.get("brand") or ""),
            ).first()

            if existing:
                results.append((existing.id, text))
                continue

            # 创建食品记录（image_url由前端根据类别动态生成稳定图片URL）
            food = Food(
                name=food_data.get("name", ""),
                brand=food_data.get("brand", ""),
                category=food_data.get("category", ""),
                image_url="",  # 留空，由前端根据食品名称+品牌生成稳定图片URL
                buy_url=food_data.get("buy_url", ""),
                ingredients=food_data.get("ingredients", ""),
                allergens=food_data.get("allergens", []),
                description=text,
                is_active=True,
                price=food_data.get("price", 0),
            )
            session.add(food)
            session.flush()

            # 创建营养记录
            nutrients = food_data.get("nutrients", {})
            nutrition = FoodNutrition(
                food_id=food.id,
                calories=nutrients.get("calories"),
                protein=nutrients.get("protein"),
                fat=nutrients.get("fat"),
                carbohydrates=nutrients.get("carbohydrates"),
                fiber=nutrients.get("fiber"),
                sugar=nutrients.get("sugar"),
                sodium=nutrients.get("sodium"),
                serving_size=food_data.get("serving_size"),
                serving_unit=food_data.get("serving_unit"),
            )
            session.add(nutrition)

            results.append((food.id, text))

        session.commit()

    logger.info(f"示例食品数据插入完成，共 {len(results)} 条")
    return results


def vectorize_foods(food_text_pairs: list[tuple[int, str]], batch_size: int = 20) -> None:
    """
    将食品文本描述向量化并存入 Chroma 向量库
    :param food_text_pairs: [(food_id, text), ...] 列表
    :param batch_size: 每批处理的数量
    """
    from app.services.embedding_service import EmbeddingService
    from app.services.vector_service import VectorService

    embedding_svc = EmbeddingService()
    vector_svc = VectorService()

    logger.info(f"开始向量化 {len(food_text_pairs)} 条食品数据...")

    for i in tqdm(range(0, len(food_text_pairs), batch_size), desc="向量化食品数据"):
        batch = food_text_pairs[i:i + batch_size]
        food_ids = [pair[0] for pair in batch]
        texts = [pair[1] for pair in batch]

        # 生成文本向量
        embeddings = embedding_svc.get_embeddings(texts)

        # 准备元数据
        metadatas = []
        for food_id, text in batch:
            metadatas.append({"food_id": food_id})

        # 存入 Chroma
        vector_svc.add_foods_batch(
            food_ids=food_ids,
            texts=texts,
            embeddings=embeddings,
            metadatas=metadatas,
        )

    logger.info(f"向量化完成，共处理 {len(food_text_pairs)} 条")


def main():
    """主函数：创建表 -> 插入数据 -> 创建测试用户 -> 向量化"""
    # 1. 初始化数据库表
    init_database()

    # 2. 插入示例食品数据
    food_text_pairs = seed_sample_foods()

    # 3. 创建测试用户
    create_test_user()

    # 4. 向量化并存入 Chroma
    if food_text_pairs:
        vectorize_foods(food_text_pairs)
    else:
        logger.warning("没有食品数据需要向量化")

    logger.info("示例数据种子初始化完成！")


if __name__ == "__main__":
    main()
