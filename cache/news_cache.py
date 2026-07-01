from typing import List, Dict, Any

from config.cache_config import get_JSon_cache, set_cache

CATEGORIES_KEY="news:categories"


async def get_cache_categories():
    return await get_JSon_cache(CATEGORIES_KEY)
#分类,配置:7200,列表:600,详情:1800,验证码:120
async def set_news_categories(data:List[Dict[str, Any]],expire:int=7200):
    return set_cache(CATEGORIES_KEY,expire,data)
