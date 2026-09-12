"""
更新食品图片URL脚本
使用picsum.photos服务，通过食品名称哈希生成稳定的图片URL
确保每个食品都有对应的、稳定的图片显示
"""

import os
import sys
import hashlib
import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# picsum.photos 支持的图片ID范围
PICSUM_MIN_ID = 1
PICSUM_MAX_ID = 1000


def get_stable_image_url(food_name: str, food_id: int) -> str:
    """
    根据食品名称和ID生成稳定的图片URL
    使用哈希算法确保相同食品始终获得相同图片
    """
    # 组合名称和ID生成唯一键
    key = f"{food_name}_{food_id}"
    # 使用MD5哈希
    hash_val = hashlib.md5(key.encode('utf-8')).hexdigest()
    # 将哈希值映射到picsum ID范围
    picsum_id = int(hash_val[:8], 16) % (PICSUM_MAX_ID - PICSUM_MIN_ID + 1) + PICSUM_MIN_ID
    
    # 返回稳定的图片URL
    return f"https://picsum.photos/id/{picsum_id}/400/400"


def update_food_images() -> int:
    """
    更新数据库中所有食品的图片URL
    :return: 更新的数量
    """
    # 直接使用SQLite连接
    db_path = os.path.join(os.path.dirname(__file__), "..", "backend", "food_guide.db")
    database_url = f"sqlite:///{db_path}"
    
    engine = create_engine(database_url, echo=False)
    SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    
    from app.models import Food
    
    db = SessionLocal()
    try:
        foods = db.query(Food).filter(Food.is_active == True).all()
        logger.info(f"共找到 {len(foods)} 个食品")

        updated = 0
        for food in foods:
            old_url = food.image_url
            new_url = get_stable_image_url(food.name, food.id)
            
            # 只有当图片URL改变时才更新
            if old_url != new_url:
                food.image_url = new_url
                updated += 1

        db.commit()
        logger.info(f"完成！更新了 {updated}/{len(foods)} 个食品的图片URL")
        return updated

    finally:
        db.close()
        engine.dispose()


def main():
    update_food_images()


if __name__ == "__main__":
    main()
