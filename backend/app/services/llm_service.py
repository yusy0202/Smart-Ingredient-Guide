"""
LLM 大模型调用服务模块
通过 OpenAI 兼容 API 调用大语言模型
"""

import logging
from typing import Optional, Generator

import httpx

from app.config import settings

logger = logging.getLogger(__name__)


# ==================== 预定义系统提示词模板 ====================

SYSTEM_PROMPT_NUTRITION = """你是一位专业的营养师和食品科学专家。请根据提供的食品信息和营养成分数据，给出专业、易懂的营养解读。

请从以下角度进行分析：
1. 热量水平评估（高/中/低）
2. 三大营养素（蛋白质、脂肪、碳水化合物）比例分析
3. 微量营养素亮点（如膳食纤维、钠含量等）
4. 适宜人群与不适宜人群
5. 饮食建议与搭配推荐

请用中文回答，语言亲切专业，适合普通消费者阅读。"""

SYSTEM_PROMPT_COMPARE = """你是一位专业的营养师。请根据提供的多个食品的营养成分对比数据，给出专业的选购建议。

请从以下角度进行对比分析：
1. 各食品的营养特点与差异
2. 热量与三大营养素对比
3. 健康角度的优劣势分析
4. 针对不同人群的推荐选择
5. 综合推荐结论

请用中文回答，使用表格或列表清晰呈现对比结果。"""

SYSTEM_PROMPT_RECOMMEND = """你是一位专业的营养顾问。请根据用户的健康档案（身高、体重、饮食偏好、忌口、过敏原），推荐适合的食品。

请从以下角度进行推荐：
1. 根据用户的BMI指数和饮食偏好，推荐营养搭配合理的食品
2. 严格排除用户忌口和过敏的食品
3. 给出推荐理由和营养亮点
4. 提供每日饮食建议

请用中文回答，推荐内容具体可操作。"""

SYSTEM_PROMPT_SEARCH = """你是一位食品导购助手。请根据用户的搜索需求，从检索到的食品信息中整理出清晰的回答。

要求：
1. 准确理解用户的搜索意图
2. 对检索结果进行总结和分类
3. 给出有针对性的选购建议
4. 如有需要，提醒过敏原信息

请用中文回答。"""


class LLMService:
    """大语言模型调用服务"""

    def __init__(self):
        self.api_base = settings.LLM_API_BASE.rstrip("/")
        self.api_key = settings.LLM_API_KEY
        self.model = settings.LLM_MODEL
        self.use_mock = not self.api_key or self.api_key.strip() == "" or self.api_key == "your-api-key-here"

    def _generate_mock_nutrition_analysis(self, food_info: str) -> str:
        """
        生成模拟营养解读（当API密钥未配置时使用）
        根据食品信息中的营养数据生成差异化解读
        """
        import re
        
        # 解析食品信息中的营养数据（使用正则表达式）
        calories = None
        protein = None
        fat = None
        sugar = None
        sodium = None
        fiber = None
        
        # 定义解析模式
        patterns = {
            'calories': r'热量[：:]?\s*([\d.]+)\s*kcal',
            'protein': r'蛋白质[：:]?\s*([\d.]+)\s*g',
            'fat': r'脂肪[：:]?\s*([\d.]+)\s*g',
            'sugar': r'糖[：:]?\s*([\d.]+)\s*g',
            'sodium': r'钠[：:]?\s*([\d.]+)\s*mg',
            'fiber': r'膳食纤维[：:]?\s*([\d.]+)\s*g',
        }
        
        for key, pattern in patterns.items():
            match = re.search(pattern, food_info)
            if match:
                value = float(match.group(1))
                if key == 'calories':
                    calories = value
                elif key == 'protein':
                    protein = value
                elif key == 'fat':
                    fat = value
                elif key == 'sugar':
                    sugar = value
                elif key == 'sodium':
                    sodium = value
                elif key == 'fiber':
                    fiber = value
        
        # 根据营养数据生成差异化解读
        calorie_level = "适中"
        if calories is not None:
            if calories < 100:
                calorie_level = "较低"
            elif calories > 300:
                calorie_level = "较高"
        
        protein_level = "适中"
        if protein is not None:
            if protein > 20:
                protein_level = "丰富"
            elif protein < 5:
                protein_level = "较低"
        
        fat_level = "适中"
        if fat is not None:
            if fat < 5:
                fat_level = "较低"
            elif fat > 20:
                fat_level = "较高"
        
        sugar_level = "适中"
        if sugar is not None:
            if sugar < 5:
                sugar_level = "较低"
            elif sugar > 20:
                sugar_level = "较高"
        
        sodium_level = "适中"
        if sodium is not None:
            if sodium > 500:
                sodium_level = "较高"
        
        fiber_level = ""
        if fiber is not None and fiber > 5:
            fiber_level = "，膳食纤维含量丰富"
        
        highlights = []
        if protein is not None and protein > 15:
            highlights.append("蛋白质含量丰富，能有效增强饱腹感")
        if fat is not None and fat < 5:
            highlights.append("脂肪含量较低，符合健康饮食标准")
        if sugar is not None and sugar < 5:
            highlights.append("糖分含量较低，适合控糖人群")
        if fiber is not None and fiber > 5:
            highlights.append("膳食纤维丰富，有助于肠道健康")
        if sodium is not None and sodium < 100:
            highlights.append("钠含量控制在合理范围内")
        
        if not highlights:
            highlights = ["营养成分均衡，适合日常饮食"]
        
        recommendations = []
        if calories is not None and calories > 300:
            recommendations.append("由于热量较高，建议控制食用量")
        if sodium is not None and sodium > 500:
            recommendations.append("钠含量较高，注意搭配清淡食物")
        if sugar is not None and sugar > 20:
            recommendations.append("糖分含量较高，建议适量食用")
        
        if not recommendations:
            recommendations = ["建议搭配蔬菜和水果一起食用，营养更均衡"]
        
        report = f"""## 营养解读报告

**📊 热量评估：**
该食品热量{calorie_level}，{"适合减肥人群食用" if calorie_level == "较低" else "适合日常饮食摄入" if calorie_level == "适中" else "建议适量食用"}。

**🥩 三大营养素分析：**
- 蛋白质含量：{protein_level}{"，每100g含" + str(protein) + "g" if protein else ""}
- 脂肪含量：{fat_level}{"，每100g含" + str(fat) + "g" if fat else ""}
- 碳水化合物：适量，能提供持续的能量{f"，每100g含糖{str(sugar)}g" if sugar else ""}{fiber_level}

**🌟 营养亮点：**
{chr(10).join(f"- {h}" for h in highlights)}

**👥 适宜人群：**
{"适合减肥人群和健身爱好者" if calorie_level == "较低" and protein_level == "丰富" else "适合大多数人群食用，尤其适合关注健康饮食的消费者"}

**💡 饮食建议：**
{chr(10).join(f"- {r}" for r in recommendations)}
"""
        
        return report

    def _generate_mock_compare_analysis(self, compare_text: str) -> str:
        """
        生成模拟对比分析（当API密钥未配置时使用）
        根据食品数据生成差异化的对比分析
        """
        # 解析食品信息（支持两种格式：【食品N】格式和食品名称:格式）
        foods = []
        current_food = {}
        lines = compare_text.split('\n')
        for line in lines:
            # 支持【食品N】格式（RAG服务生成）
            if line.startswith('【食品') and '】' in line:
                if current_food:
                    foods.append(current_food)
                current_food = {'name': line.split('】')[1].strip()}
            # 支持食品名称:格式
            elif '食品名称:' in line:
                if current_food:
                    foods.append(current_food)
                current_food = {'name': line.replace('食品名称:', '').strip()}
            # 解析营养成分（支持多种格式）
            elif '热量' in line and 'kcal' in line:
                try:
                    # 支持"热量: 65 kcal"和"热量65kcal"格式
                    import re
                    match = re.search(r'热量[：:]?\s*([\d.]+)\s*kcal', line)
                    if match:
                        current_food['calories'] = float(match.group(1))
                except:
                    pass
            elif '蛋白质' in line and 'g' in line:
                try:
                    import re
                    match = re.search(r'蛋白质[：:]?\s*([\d.]+)\s*g', line)
                    if match:
                        current_food['protein'] = float(match.group(1))
                except:
                    pass
            elif '脂肪' in line and 'g' in line:
                try:
                    import re
                    match = re.search(r'脂肪[：:]?\s*([\d.]+)\s*g', line)
                    if match:
                        current_food['fat'] = float(match.group(1))
                except:
                    pass
            elif '碳水化合物' in line and 'g' in line:
                try:
                    import re
                    match = re.search(r'碳水化合物[：:]?\s*([\d.]+)\s*g', line)
                    if match:
                        current_food['carbohydrates'] = float(match.group(1))
                except:
                    pass
            elif '膳食纤维' in line and 'g' in line:
                try:
                    import re
                    match = re.search(r'膳食纤维[：:]?\s*([\d.]+)\s*g', line)
                    if match:
                        current_food['fiber'] = float(match.group(1))
                except:
                    pass
            elif '糖' in line and 'g' in line:
                try:
                    import re
                    match = re.search(r'糖[：:]?\s*([\d.]+)\s*g', line)
                    if match:
                        current_food['sugar'] = float(match.group(1))
                except:
                    pass
        if current_food:
            foods.append(current_food)
        
        # 生成对比分析
        if len(foods) == 0:
            return """## 食品对比分析

**📈 综合对比：**
未获取到食品数据，请重新选择食品进行对比。"""
        
        # 找出各项指标最优的食品
        lowest_calories = None
        highest_protein = None
        lowest_fat = None
        lowest_sugar = None
        highest_fiber = None
        
        for food in foods:
            if lowest_calories is None or (food.get('calories') and food['calories'] < lowest_calories['calories']):
                lowest_calories = food
            if highest_protein is None or (food.get('protein') and food['protein'] > highest_protein['protein']):
                highest_protein = food
            if lowest_fat is None or (food.get('fat') and food['fat'] < lowest_fat['fat']):
                lowest_fat = food
            if lowest_sugar is None or (food.get('sugar') and food['sugar'] < lowest_sugar['sugar']):
                lowest_sugar = food
            if highest_fiber is None or (food.get('fiber') and food['fiber'] > highest_fiber['fiber']):
                highest_fiber = food
        
        # 生成推荐选择
        recommendations = []
        if lowest_calories:
            recommendations.append(f"- 追求低热量：{lowest_calories['name']}（{lowest_calories.get('calories', 0)} kcal）")
        if highest_protein:
            recommendations.append(f"- 追求高蛋白：{highest_protein['name']}（{highest_protein.get('protein', 0)}g）")
        if lowest_fat:
            recommendations.append(f"- 追求低脂：{lowest_fat['name']}（{lowest_fat.get('fat', 0)}g）")
        if lowest_sugar:
            recommendations.append(f"- 追求低糖：{lowest_sugar['name']}（{lowest_sugar.get('sugar', 0)}g）")
        if highest_fiber:
            recommendations.append(f"- 追求高纤维：{highest_fiber['name']}（{highest_fiber.get('fiber', 0)}g）")
        
        # 生成营养特点分析
        features = []
        for food in foods:
            feature_text = f"**{food['name']}**："
            if food.get('calories'):
                if food['calories'] < 100:
                    feature_text += "热量较低，"
                elif food['calories'] > 300:
                    feature_text += "热量较高，"
            if food.get('protein'):
                if food['protein'] > 15:
                    feature_text += "蛋白质丰富，"
                elif food['protein'] < 5:
                    feature_text += "蛋白质较低，"
            if food.get('fat'):
                if food['fat'] < 5:
                    feature_text += "脂肪含量低，"
                elif food['fat'] > 20:
                    feature_text += "脂肪含量较高，"
            if food.get('sugar'):
                if food['sugar'] < 5:
                    feature_text += "糖分含量低，"
                elif food['sugar'] > 20:
                    feature_text += "糖分含量较高，"
            if food.get('fiber') and food['fiber'] > 5:
                feature_text += "膳食纤维丰富，"
            if feature_text.endswith("，"):
                feature_text = feature_text[:-1]
            if feature_text != f"**{food['name']}**：":
                features.append(feature_text)
        
        report = f"""## 食品对比分析

**📈 综合对比：**
本次对比共 {len(foods)} 款食品，各款产品营养特点各有差异，可根据个人需求和健康目标选择。

**🥇 推荐选择：**
{chr(10).join(recommendations)}

**🌟 各款食品营养特点：**
{chr(10).join(f"- {f}" for f in features)}

**💡 选购建议：**
1. **减肥人群**：优先选择热量和脂肪较低的产品
2. **健身人群**：优先选择蛋白质含量高的产品
3. **控糖人群**：关注糖分含量，选择低糖产品
4. **肠道健康**：选择膳食纤维丰富的产品

**⚠️ 温馨提示：**
食品的营养价值只是参考，均衡饮食和适量运动才是健康的基础。建议结合自身情况合理搭配食用。"""
        
        return report

    def _generate_mock_recommendation(self, user_info: str, foods_text: str) -> str:
        """
        生成模拟个性化推荐
        """
        return """## 个性化食品推荐

根据您的健康档案，为您推荐以下食品：

**🌟 推荐理由：**
- 符合您的饮食偏好
- 营养成分均衡
- 不含您的过敏原

**💡 每日饮食建议：**
1. 早餐：选择高蛋白、低GI的食品
2. 午餐：保证足够的蛋白质和蔬菜摄入
3. 晚餐：清淡为主，减少脂肪摄入
4. 加餐：选择坚果、水果等健康零食

**🥗 健康提示：**
- 保持饮食多样化
- 适量运动
- 多喝水

祝您健康！"""

    def chat(
        self,
        messages: list[dict],
        stream: bool = False,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> str:
        """
        调用大模型进行对话（非流式）
        :param messages: 消息列表 [{"role": "system/user/assistant", "content": "..."}]
        :param stream: 是否流式输出
        :param temperature: 生成温度
        :param max_tokens: 最大生成token数
        :return: 模型生成的回复文本
        """
        # 如果未配置API密钥，使用模拟模式
        if self.use_mock:
            user_content = ""
            system_prompt = ""
            for msg in messages:
                if msg["role"] == "user":
                    user_content = msg["content"]
                elif msg["role"] == "system":
                    system_prompt = msg["content"]
            
            # 根据系统提示词判断生成哪种模拟内容
            if "营养解读" in system_prompt:
                return self._generate_mock_nutrition_analysis(user_content)
            elif "对比" in system_prompt:
                return self._generate_mock_compare_analysis(user_content)
            elif "推荐" in system_prompt:
                return self._generate_mock_recommendation(user_content, "")
            else:
                return "AI服务正在维护中，暂时无法提供智能分析。请稍后再试。"

        try:
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            }
            payload = {
                "model": self.model,
                "messages": messages,
                "stream": stream,
                "temperature": temperature,
                "max_tokens": max_tokens,
            }

            with httpx.Client(timeout=120.0) as client:
                response = client.post(
                    f"{self.api_base}/chat/completions",
                    headers=headers,
                    json=payload,
                )
                response.raise_for_status()
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                return content

        except httpx.HTTPError as e:
            logger.error(f"LLM API 调用失败: {e}")
            return f"AI服务暂时不可用，请稍后重试。（错误信息：{str(e)}）"
        except (KeyError, IndexError) as e:
            logger.error(f"LLM API 返回数据解析失败: {e}")
            return "AI服务返回数据异常，请稍后重试。"

    def chat_stream(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> Generator[str, None, None]:
        """
        调用大模型进行流式对话
        :param messages: 消息列表
        :param temperature: 生成温度
        :param max_tokens: 最大生成token数
        :yield: 逐个token的文本片段
        """
        try:
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            }
            payload = {
                "model": self.model,
                "messages": messages,
                "stream": True,
                "temperature": temperature,
                "max_tokens": max_tokens,
            }

            with httpx.Client(timeout=120.0) as client:
                with client.stream(
                    "POST",
                    f"{self.api_base}/chat/completions",
                    headers=headers,
                    json=payload,
                ) as response:
                    response.raise_for_status()
                    for line in response.iter_lines():
                        if not line or not line.startswith("data: "):
                            continue
                        data_str = line[6:]  # 去掉 "data: " 前缀
                        if data_str.strip() == "[DONE]":
                            break
                        import json
                        try:
                            chunk = json.loads(data_str)
                            delta = chunk["choices"][0]["delta"]
                            if "content" in delta and delta["content"]:
                                yield delta["content"]
                        except (json.JSONDecodeError, KeyError, IndexError):
                            continue

        except httpx.HTTPError as e:
            logger.error(f"LLM 流式调用失败: {e}")
            yield f"AI服务暂时不可用。（错误信息：{str(e)}）"

    def build_messages(
        self,
        system_prompt: str,
        user_content: str,
        history: Optional[list[dict]] = None,
    ) -> list[dict]:
        """
        构建对话消息列表
        :param system_prompt: 系统提示词
        :param user_content: 用户消息内容
        :param history: 历史对话消息（可选）
        :return: 完整的消息列表
        """
        messages = [{"role": "system", "content": system_prompt}]
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": user_content})
        return messages
