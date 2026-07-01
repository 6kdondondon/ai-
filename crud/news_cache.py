from aiomysql.sa import result
from fastapi.encoders import jsonable_encoder
from select import select
from sqlalchemy.ext.asyncio import AsyncSession

from cache.news_cache import get_cache_categories, set_news_categories
from models.news import Category,News
from sqlalchemy.orm import Session
from sqlalchemy import create_engine,select,func,update



#此处使用到数据库，需要添加AsyncSession数据库会话，此处只是功能，并不提交事务
async def get_categories(db: AsyncSession, skip: int = 0, limit: int = 100):
    stmt=await   get_cache_categories()
    if stmt:
        return stmt
    result=await db.execute(select(Category).offset(skip).limit(limit))
    categories= result.scalars().all()#orm格式
    #写入缓存，转换成json格式
    if categories:
        news_categories=jsonable_encoder(categories)
        await set_news_categories(news_categories)
    return categories



#获取新闻资讯
async def get_news_list(db: AsyncSession, category_id: int,skip: int = 0, limit: int = 10):
    stmt = select(News).where(News.category_id == category_id).offset(skip).limit(limit)
    result=await db.execute(stmt)
    return result.scalars().all()

#统计获取到的新闻的总数
async def get_news_count(db: AsyncSession, category_id: int):
    stmt1 = select(func.count(News.id)).where(News.category_id == category_id)
    result=await db.execute(stmt1)
    return result.scalar_one()

#获取新闻详情
async def get_news_details(db: AsyncSession, news_id: int):
    stmt = select(News).where(News.id == news_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

#每次访问增加浏览量
async def increase_news_views(db: AsyncSession, news_id: int):
    stmt = update(News).where(News.id == news_id).values(views=News.views + 1)
    result = await db.execute(stmt)
    await db.commit()
    #更好的写法
    return result.rowcount>0


#访问新闻时推荐相关新闻
async def get_related_news(db: AsyncSession,  category_id: int, news_id: int,limit: int = 5):
    stmt=select(News).where(News.category_id == category_id,News.id != news_id).order_by(News.views.desc(),News.publish_time.desc()).limit(limit)
    result=await db.execute(stmt)
    return [{"code": 200,
      "message": "success",
      "data": {
        "id": news_detail.id,#此处报错引用有问题是因为此处return里需要添加中括号
        "title": news_detail.title,
        "content": news_detail.content,
        "image": news_detail.image,
        "author": news_detail.author,
        "publishTime": news_detail.publish_time,
        "categoryId": news_detail.category_id,
          "views": news_detail.views}
      }for news_detail in result.scalars().all()]