"""
RAG 检索增强生成服务模块
组合向量检索 + BM25 + 重排序 + LLM生成，实现完整的RAG流程
"""

import json
import logging
from typing import Optional

from rank_bm25 import BM25Okapi
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.config import settings
from app.database import SessionLocal
from app.models import Food, FoodNutrition, User, UserHealthProfile
from app.services.embedding_service import EmbeddingService
from app.services.vector_service import VectorService
from app.services.llm_service import (
    LLMService,
    SYSTEM_PROMPT_NUTRITION,
    SYSTEM_PROMPT_COMPARE,
    SYSTEM_PROMPT_RECOMMEND,
    SYSTEM_PROMPT_SEARCH,
)

logger = logging.getLogger(__name__)


class RAGService:
    """RAG检索增强生成服务"""

    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.vector_service = VectorService()
        self.llm_service = LLMService()
        # BM25 索引缓存：语料签名不变时复用，避免每次检索重建全量索引
        self._bm25_cache = {"signature": None, "bm25": None, "food_ids": []}

    def search_and_generate(
        self,
        query: str,
        user_id: Optional[int] = None,
        top_k: int = 10,
    ) -> list[dict]:
        """
        语义检索：向量检索 + BM25混合检索 + 重排序
        :param query: 用户查询文本
        :param user_id: 用户ID（用于个性化过滤）
        :param top_k: 返回结果数量
        :return: 检索结果列表
        """
        # 1. 向量检索
        query_embedding = self.embedding_service.get_embedding(query)
        vector_results = self.vector_service.search(
            query_embedding=query_embedding,
            top_k=top_k * 2,  # 多取一些用于后续重排序
        )

        # 2. BM25 关键词检索（补充召回）
        bm25_results = self._bm25_search(query, top_k=top_k * 2)

        # 3&4. RRF 倒数排名融合（基于排名而非原始分数，两路分数尺度不可比）
        reranked = self._rrf_fuse(vector_results, bm25_results, top_k=top_k)

        # 5. 如果有用户ID，根据健康档案进行个性化过滤
        if user_id:
            reranked = self._personalize_filter(reranked, user_id)

        return reranked

    def generate_nutrition_analysis(self, food_id: int) -> str:
        """
        生成AI营养解读
        :param food_id: 食品ID
        :return: AI生成的营养解读文本
        """
        db: Session = SessionLocal()
        try:
            # 查询食品及其营养数据
            food = db.query(Food).filter(Food.id == food_id).first()
            if not food:
                return "未找到该食品信息。"

            # 构建食品信息文本
            food_info = self._build_food_info_text(food)

            # 调用LLM生成营养解读
            messages = self.llm_service.build_messages(
                system_prompt=SYSTEM_PROMPT_NUTRITION,
                user_content=f"请对以下食品进行营养解读：\n\n{food_info}",
            )
            analysis = self.llm_service.chat(messages)
            return analysis

        except Exception as e:
            logger.error(f"生成营养解读失败: food_id={food_id}, error={e}")
            return f"营养解读生成失败：{str(e)}"
        finally:
            db.close()

    def generate_compare_analysis(self, foods_data: list[dict]) -> str:
        """
        生成AI食品对比分析
        :param foods_data: 食品数据列表
        :return: AI生成的对比分析文本
        """
        try:
            # 构建对比数据文本
            compare_text = "以下是需要对比的食品信息：\n\n"
            for i, food in enumerate(foods_data, 1):
                compare_text += f"【食品{i}】{food.get('name', '未知')}\n"
                compare_text += f"品牌：{food.get('brand', '未知')}\n"
                compare_text += f"分类：{food.get('category', '未知')}\n"
                if food.get("ingredients"):
                    compare_text += f"成分：{food['ingredients']}\n"
                if food.get("nutrition"):
                    n = food["nutrition"]
                    compare_text += "营养成分：\n"
                    compare_text += f"  热量: {n.get('calories', 'N/A')} kcal\n"
                    compare_text += f"  蛋白质: {n.get('protein', 'N/A')} g\n"
                    compare_text += f"  脂肪: {n.get('fat', 'N/A')} g\n"
                    compare_text += f"  碳水化合物: {n.get('carbohydrates', 'N/A')} g\n"
                    compare_text += f"  膳食纤维: {n.get('fiber', 'N/A')} g\n"
                    compare_text += f"  糖: {n.get('sugar', 'N/A')} g\n"
                    compare_text += f"  钠: {n.get('sodium', 'N/A')} mg\n"
                    if n.get("serving_size"):
                        compare_text += f"  份量: {n['serving_size']} {n.get('serving_unit', 'g')}\n"
                compare_text += "\n"

            # 调用LLM生成对比分析
            messages = self.llm_service.build_messages(
                system_prompt=SYSTEM_PROMPT_COMPARE,
                user_content=compare_text,
            )
            analysis = self.llm_service.chat(messages)
            return analysis

        except Exception as e:
            logger.error(f"生成对比分析失败: error={e}")
            return f"对比分析生成失败：{str(e)}"

    def generate_recommendation(self, user_id: int) -> dict:
        """
        生成个性化食品推荐
        :param user_id: 用户ID
        :return: 推荐结果字典
        """
        db: Session = SessionLocal()
        try:
            # 查询用户健康档案
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return {"error": "用户不存在"}

            profile = user.health_profile
            
            # 如果用户没有健康档案，降级为推荐热门食品
            if not profile:
                return self._generate_popular_recommendations(db, user_id)

            # 构建用户健康信息文本
            user_info = self._build_user_profile_text(profile)

            # 根据用户偏好构造搜索查询
            search_query = self._build_recommendation_query(profile)

            # 向量检索相关食品
            query_embedding = self.embedding_service.get_embedding(search_query)
            vector_results = self.vector_service.search(
                query_embedding=query_embedding,
                top_k=20,
            )

            # 过滤掉含过敏原的食品
            filtered_results = self._filter_allergens(vector_results, profile)

            # 如果向量搜索结果为空，降级为热门推荐
            if not filtered_results:
                logger.info(f"向量搜索结果为空，降级为热门推荐")
                return self._generate_popular_recommendations(db, user_id)

            # 取top结果作为推荐
            top_recommendations = filtered_results[:10]

            # 调用LLM生成推荐建议
            foods_text = "检索到的相关食品：\n"
            for item in top_recommendations:
                meta = item.get("metadata", {})
                foods_text += f"- {meta.get('name', '未知')} (品牌: {meta.get('brand', '未知')}, 相似度: {item.get('score', 0):.2f})\n"

            messages = self.llm_service.build_messages(
                system_prompt=SYSTEM_PROMPT_RECOMMEND,
                user_content=f"用户健康档案：\n{user_info}\n\n{foods_text}",
            )
            recommendation_text = self.llm_service.chat(messages)

            # 获取推荐食品的详细信息，检查过敏原和忌口
            detailed_recommendations = []
            for item in top_recommendations:
                food_id = item["food_id"]
                food = db.query(Food).filter(Food.id == food_id).first()
                if food:
                    warnings = self._check_food_warnings(food, profile)
                    detailed_recommendations.append({
                        "food_id": food_id,
                        "name": item.get("metadata", {}).get("name", ""),
                        "brand": item.get("metadata", {}).get("brand", ""),
                        "score": item.get("score", 0),
                        "price": food.price,
                        "allergens": food.allergens if isinstance(food.allergens, list) else [],
                        "warnings": warnings,
                    })
                else:
                    detailed_recommendations.append({
                        "food_id": food_id,
                        "name": item.get("metadata", {}).get("name", ""),
                        "brand": item.get("metadata", {}).get("brand", ""),
                        "score": item.get("score", 0),
                        "price": 0,
                        "allergens": [],
                        "warnings": [],
                    })

            return {
                "user_profile": {
                    "height": profile.height,
                    "weight": profile.weight,
                    "diet_preference": profile.diet_preference,
                    "allergies": profile.allergies,
                    "aversions": profile.aversions,
                },
                "recommendations": detailed_recommendations,
                "analysis": recommendation_text,
            }

        except Exception as e:
            logger.error(f"生成个性化推荐失败: user_id={user_id}, error={e}")
            return {"error": f"推荐生成失败：{str(e)}"}
        finally:
            db.close()

    def _generate_popular_recommendations(self, db: Session, user_id: int) -> dict:
        """
        生成热门食品推荐（当用户没有健康档案时使用）
        :param db: 数据库会话
        :param user_id: 用户ID
        :return: 推荐结果字典
        """
        try:
            # 查询用户健康档案（如果有的话）
            user = db.query(User).filter(User.id == user_id).first()
            profile = user.health_profile if user else None
            
            # 查询热门食品（最近更新的活跃食品）
            popular_foods = db.query(Food).filter(
                Food.is_active == True
            ).order_by(Food.updated_at.desc()).limit(8).all()

            if not popular_foods:
                return {"error": "暂无推荐食品"}

            # 获取食品的营养信息
            recommendations = []
            for food in popular_foods:
                nutrition = food.nutrition
                
                # 检查警告（如果用户有健康档案）
                warnings = []
                if profile:
                    warnings = self._check_food_warnings(food, profile)
                
                food_info = {
                    "food_id": food.id,
                    "name": food.name,
                    "brand": food.brand or "",
                    "score": 0.8 - (len(recommendations) * 0.05),  # 递减评分
                    "price": food.price if food.price and food.price > 0 else 0,
                    "allergens": food.allergens if isinstance(food.allergens, list) else [],
                    "warnings": warnings,
                    "nutrition": {
                        "calories": nutrition.calories if nutrition else None,
                        "protein": nutrition.protein if nutrition else None,
                        "fat": nutrition.fat if nutrition else None,
                    }
                }
                recommendations.append(food_info)

            # 生成推荐说明
            analysis = "根据您的情况，为您推荐以下热门食品：\n\n"
            for i, rec in enumerate(recommendations[:4], 1):
                analysis += f"{i}. {rec['name']} ({rec['brand']})"
                if rec['price'] and rec['price'] > 0:
                    analysis += f" ¥{rec['price']:.2f}"
                analysis += "\n"
                if rec['nutrition']['calories']:
                    analysis += f"   热量: {rec['nutrition']['calories']} kcal"
                    if rec['nutrition']['protein']:
                        analysis += f", 蛋白质: {rec['nutrition']['protein']}g"
                    analysis += "\n"
            analysis += "\n💡 完善健康档案后，可获得更精准的个性化推荐！"

            return {
                "user_profile": {
                    "height": profile.height if profile else None,
                    "weight": profile.weight if profile else None,
                    "diet_preference": profile.diet_preference if profile else None,
                    "allergies": profile.allergies if profile else None,
                    "aversions": profile.aversions if profile else None,
                } if profile else None,
                "recommendations": recommendations[:8],
                "analysis": analysis,
                "tip": "完善健康档案可获得个性化推荐"
            }

        except Exception as e:
            logger.error(f"生成热门推荐失败: user_id={user_id}, error={e}")
            return {"error": f"推荐生成失败：{str(e)}"}

    # ==================== 内部辅助方法 ====================

    def _bm25_search(self, query: str, top_k: int = 20) -> list[dict]:
        """
        BM25关键词检索
        :param query: 查询文本
        :param top_k: 返回数量
        :return: 检索结果列表
        """
        db: Session = SessionLocal()
        try:
            # 先用轻量聚合查询得到语料签名，避免每次检索都把全表文本读出来重建索引
            total, max_id = db.query(
                func.count(Food.id), func.max(Food.id)
            ).filter(Food.is_active == True).one()
            if not total:
                return []

            signature = (total, max_id)
            if self._bm25_cache["signature"] != signature:
                foods = db.query(Food).filter(Food.is_active == True).all()
                corpus = []
                food_ids = []
                for food in foods:
                    doc = f"{food.name} {food.brand or ''} {food.category or ''} {food.ingredients or ''}"
                    corpus.append(self._tokenize(doc))
                    food_ids.append(food.id)
                self._bm25_cache = {
                    "signature": signature,
                    # BM25Okapi 在构造时统计词频与文档频率，重建成本高，故缓存
                    "bm25": BM25Okapi(corpus),
                    "food_ids": food_ids,
                }
                logger.info(f"BM25 索引重建完成: documents={len(food_ids)}")

            bm25: BM25Okapi = self._bm25_cache["bm25"]
            food_ids: list[int] = self._bm25_cache["food_ids"]

            scores = bm25.get_scores(self._tokenize(query))

            # 取top_k结果
            top_indices = sorted(
                range(len(scores)),
                key=lambda i: scores[i],
                reverse=True,
            )[:top_k]

            results = []
            for idx in top_indices:
                if scores[idx] > 0:  # 只返回有正分数的结果
                    results.append({
                        "food_id": food_ids[idx],
                        "score": float(scores[idx]),
                        "source": "bm25",
                    })

            return results

        except Exception as e:
            logger.error(f"BM25检索失败: {e}")
            return []
        finally:
            db.close()

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        """
        中文切词：单字 unigram + 相邻二元 bigram。

        中文没有空格，原实现按单字切分会丢掉"无糖""全麦""代餐"这类词的
        字序信息，导致关键词召回不准；用 bigram 可以在不引入第三方分词词典
        的前提下恢复大部分词级信号，查询与文档使用同一套切分规则。
        """
        chars = [c for c in text.lower() if not c.isspace()]
        tokens = list(chars)
        tokens.extend(chars[i] + chars[i + 1] for i in range(len(chars) - 1))
        return tokens

    def _rrf_fuse(
        self,
        vector_results: list[dict],
        bm25_results: list[dict],
        top_k: int = 10,
        rrf_k: int = 60,
        vector_weight: float = 0.7,
        bm25_weight: float = 0.3,
    ) -> list[dict]:
        """
        RRF（Reciprocal Rank Fusion）倒数排名融合。

        只使用两路的排名而不使用原始分数：余弦相似度落在 0~1，BM25 分数无上界，
        直接按分数加权需要归一化，而除以当前批次最大值的归一化会被单条异常高分
        拉偏。RRF 用 1/(k+rank) 把两路折算到同一尺度，天然规避该问题。

        公式：score(d) = Σ w_i / (rrf_k + rank_i(d))，rank 从 1 开始
        """
        fused: dict[int, dict] = {}

        def accumulate(results: list[dict], weight: float, score_key: str) -> None:
            for rank, item in enumerate(results, start=1):
                fid = item["food_id"]
                entry = fused.get(fid)
                if entry is None:
                    entry = {
                        "food_id": fid,
                        "vector_score": 0,
                        "bm25_score": 0,
                        "metadata": item.get("metadata", {}),
                        "document": item.get("document", ""),
                        "rrf_score": 0.0,
                    }
                    fused[fid] = entry
                elif not entry["metadata"] and item.get("metadata"):
                    # 仅向量库侧存有 metadata/document，BM25 侧只有 id 和分数
                    entry["metadata"] = item["metadata"]
                    entry["document"] = item.get("document", "")
                entry[score_key] = item.get("score", 0)
                entry["rrf_score"] += weight / (rrf_k + rank)

        accumulate(vector_results, vector_weight, "vector_score")
        accumulate(bm25_results, bm25_weight, "bm25_score")

        ranked = sorted(fused.values(), key=lambda x: x["rrf_score"], reverse=True)[:top_k]
        for item in ranked:
            item["final_score"] = round(item.pop("rrf_score"), 6)
        return ranked

    def _personalize_filter(
        self,
        results: list[dict],
        user_id: int,
    ) -> list[dict]:
        """
        根据用户健康档案过滤结果（排除过敏食品，降权忌口食品）
        """
        db: Session = SessionLocal()
        try:
            profile = db.query(UserHealthProfile).filter(
                UserHealthProfile.user_id == user_id
            ).first()

            if not profile or not profile.allergies:
                return results

            allergies = profile.allergies if isinstance(profile.allergies, list) else []

            # 过滤掉含过敏原的食品
            filtered = []
            for item in results:
                meta = item.get("metadata", {})
                food_allergens = meta.get("allergens", [])
                if isinstance(food_allergens, str):
                    try:
                        food_allergens = json.loads(food_allergens)
                    except json.JSONDecodeError:
                        food_allergens = []

                # 检查是否包含用户过敏原
                has_allergen = False
                if allergies and food_allergens:
                    for allergen in allergies:
                        if allergen in food_allergens:
                            has_allergen = True
                            break

                if not has_allergen:
                    filtered.append(item)

            return filtered

        except Exception as e:
            logger.error(f"个性化过滤失败: {e}")
            return results
        finally:
            db.close()

    def _filter_allergens(
        self,
        results: list[dict],
        profile: UserHealthProfile,
    ) -> list[dict]:
        """过滤掉含过敏原的检索结果"""
        if not profile.allergies:
            return results

        allergies = profile.allergies if isinstance(profile.allergies, list) else []
        if not allergies:
            return results

        filtered = []
        for item in results:
            meta = item.get("metadata", {})
            food_allergens = meta.get("allergens", [])
            if isinstance(food_allergens, str):
                try:
                    food_allergens = json.loads(food_allergens)
                except json.JSONDecodeError:
                    food_allergens = []

            has_allergen = False
            if food_allergens:
                for allergen in allergies:
                    if allergen in food_allergens:
                        has_allergen = True
                        break

            if not has_allergen:
                filtered.append(item)

        return filtered

    @staticmethod
    def _build_food_info_text(food: Food) -> str:
        """构建食品信息文本（用于LLM输入）"""
        text = f"食品名称：{food.name}\n"
        text += f"品牌：{food.brand or '未知'}\n"
        text += f"分类：{food.category or '未知'}\n"
        if food.ingredients:
            text += f"成分：{food.ingredients}\n"
        if food.allergens:
            text += f"过敏原：{', '.join(food.allergens) if isinstance(food.allergens, list) else food.allergens}\n"
        if food.description:
            text += f"描述：{food.description}\n"

        if food.nutrition:
            n = food.nutrition
            text += "\n营养成分：\n"
            text += f"  热量: {n.calories or 'N/A'} kcal\n"
            text += f"  蛋白质: {n.protein or 'N/A'} g\n"
            text += f"  脂肪: {n.fat or 'N/A'} g\n"
            text += f"  碳水化合物: {n.carbohydrates or 'N/A'} g\n"
            text += f"  膳食纤维: {n.fiber or 'N/A'} g\n"
            text += f"  糖: {n.sugar or 'N/A'} g\n"
            text += f"  钠: {n.sodium or 'N/A'} mg\n"
            if n.serving_size:
                text += f"  每份: {n.serving_size} {n.serving_unit or 'g'}\n"

        return text

    @staticmethod
    def _build_user_profile_text(profile: UserHealthProfile) -> str:
        """构建用户健康档案文本"""
        text = ""
        if profile.height:
            text += f"身高：{profile.height} cm\n"
        if profile.weight:
            text += f"体重：{profile.weight} kg\n"
            # 计算BMI
            if profile.height:
                height_m = profile.height / 100
                bmi = profile.weight / (height_m ** 2)
                text += f"BMI指数：{bmi:.1f}\n"
        if profile.diet_preference:
            text += f"饮食偏好：{profile.diet_preference}\n"
        if profile.aversions:
            text += f"忌口：{', '.join(profile.aversions) if isinstance(profile.aversions, list) else profile.aversions}\n"
        if profile.allergies:
            text += f"过敏原：{', '.join(profile.allergies) if isinstance(profile.allergies, list) else profile.allergies}\n"
        return text or "用户未填写健康档案"

    @staticmethod
    def _build_recommendation_query(profile: UserHealthProfile) -> str:
        """根据健康档案构造推荐搜索查询"""
        parts = []
        if profile.diet_preference:
            parts.append(profile.diet_preference)
        if profile.height and profile.weight:
            height_m = profile.height / 100
            bmi = profile.weight / (height_m ** 2)
            if bmi < 18.5:
                parts.append("高热量高蛋白增重食品")
            elif bmi > 24:
                parts.append("低热量低脂减重食品")
            else:
                parts.append("均衡营养健康食品")
        if not parts:
            parts.append("健康营养食品推荐")
        return " ".join(parts)
    
    @staticmethod
    def _check_food_warnings(food: Food, profile: UserHealthProfile) -> list:
        """
        检查食品是否含有用户的过敏原或忌口食材
        :param food: 食品对象
        :param profile: 用户健康档案
        :return: 警告信息列表
        """
        warnings = []
        
        # 检查过敏原
        if profile.allergies and food.allergens:
            user_allergies = profile.allergies if isinstance(profile.allergies, list) else []
            food_allergens = food.allergens if isinstance(food.allergens, list) else []
            
            for allergen in user_allergies:
                if allergen in food_allergens:
                    warnings.append({
                        "type": "allergen",
                        "message": f"含有您的过敏原: {allergen}"
                    })
        
        # 检查忌口食材
        if profile.aversions and food.ingredients:
            user_aversions = profile.aversions if isinstance(profile.aversions, list) else []
            ingredients_text = food.ingredients.lower()
            
            for aversion in user_aversions:
                if aversion.lower() in ingredients_text:
                    warnings.append({
                        "type": "aversion",
                        "message": f"含有您忌口的食材: {aversion}"
                    })
        
        return warnings
