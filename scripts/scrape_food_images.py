"""
从 Bing 图片搜索爬取食品图片并更新到数据库
"""
import os
import sys
import time
import logging
import hashlib
from pathlib import Path

import httpx
import urllib.parse
from tqdm import tqdm

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# 图片保存目录
IMAGE_DIR = os.path.join(os.path.dirname(__file__), "..", "backend", "static", "food_images")
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}


def search_image_url(query: str) -> str | None:
    """使用 Pollinations.ai 免费AI图片生成服务获取食品图片URL"""
    # 将查询转为英文提示词（更适合AI生成）
    prompt = f"Chinese food product {query}, clean product photography, white background, high quality"
    img_url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}?width=600&height=600&nofeed=true"
    return img_url


def download_image(url: str, save_path: str) -> bool:
    """下载图片到指定路径"""
    try:
        with httpx.Client(timeout=30.0, follow_redirects=True) as client:
            response = client.get(url, headers=HEADERS)
            response.raise_for_status()

            content_type = response.headers.get("content-type", "")
            # pollinations.ai 有时不返回标准 image content-type，宽容处理
            if len(response.content) < 500:
                return False

            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            with open(save_path, "wb") as f:
                f.write(response.content)
            return True

    except Exception as e:
        logger.debug(f"下载图片失败 '{url}': {e}")
        return False


def scrape_and_update(limit: int = 0, delay: float = 1.5) -> int:
    """
    遍历数据库中无图片的食品，爬取图片并更新
    :param limit: 0表示所有，>0表示限制数量
    :param delay: 请求间隔(秒)
    :return: 成功更新的数量
    """
    from app.database import SessionLocal
    from app.models import Food

    db = SessionLocal()
    try:
        query = db.query(Food).filter(Food.is_active == True)
        foods = query.order_by(Food.id.desc()).all()

        # 过滤掉已有图片的
        to_scrape = [f for f in foods if not f.image_url]
        if limit > 0:
            to_scrape = to_scrape[:limit]

        logger.info(f"共 {len(foods)} 个食品，{len(to_scrape)} 个缺少图片")

        updated = 0
        for food in tqdm(to_scrape, desc="爬取食品图片"):
            query_text = f"{food.name} {food.brand}" if food.brand else food.name
            if food.category:
                query_text += f" {food.category}"

            # 搜索图片
            img_url = search_image_url(query_text)
            if not img_url:
                # 仅用名称再试一次
                img_url = search_image_url(food.name)

            if not img_url:
                time.sleep(delay * 0.5)
                continue

            # 下载图片
            ext = ".jpg"
            save_path = os.path.join(IMAGE_DIR, f"{food.id}{ext}")
            if download_image(img_url, save_path):
                # 更新数据库
                food.image_url = f"/static/food_images/{food.id}{ext}"
                db.commit()
                updated += 1

            time.sleep(delay)

        logger.info(f"完成！更新了 {updated}/{len(to_scrape)} 个食品的图片")
        return updated

    finally:
        db.close()


def main():
    import argparse
    parser = argparse.ArgumentParser(description="爬取食品图片")
    parser.add_argument("--limit", type=int, default=20, help="限制爬取数量（默认20）")
    parser.add_argument("--delay", type=float, default=2.0, help="请求间隔秒数（默认2.0）")
    args = parser.parse_args()

    Path(IMAGE_DIR).mkdir(parents=True, exist_ok=True)
    scrape_and_update(limit=args.limit, delay=args.delay)


if __name__ == "__main__":
    main()
