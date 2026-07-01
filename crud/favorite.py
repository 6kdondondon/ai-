from sqlalchemy import select, delete, func
from sqlalchemy.ext.asyncio import AsyncSession

from models.favorite import Favorite
from models.news import News


async def is_user_favorite(db:AsyncSession, user_id:int,news_id:int):
    stmt=select(Favorite).where(Favorite.user_id == user_id,Favorite.news_id == news_id)
    result=await db.execute(stmt)
    await db.commit()
    return result.scalars().first() is not None


async def add_favorite(db:AsyncSession, user_id:int, news_id:int):
    add_favorite = Favorite(user_id=user_id,news_id=news_id)
    db.add(add_favorite)
    await db.commit()
    await db.refresh(add_favorite)
    return add_favorite


async def delete_user_favorite(db:AsyncSession, user_id:int, news_id:int):
    stmt=delete(Favorite).where(Favorite.user_id == user_id,Favorite.news_id == news_id)
    result=await db.execute(stmt)
    await db.commit()
    return result.rowcount>0


async def get_favorite_list(db:AsyncSession, user_id:int, page:int=1,page_size:int=10):
    #总量+收藏的新闻列表
    stmt=select(func.count(Favorite.id)).where(Favorite.user_id == user_id)#?有点疑惑。一会去看看怎么事
    result=await db.execute(stmt)
    total=result.scalars().one_or_none()
    #获取新闻列表->联表查询join()+收藏时间排序+分页
    offset=(page-1)*page_size
    stmt2=(select(News,Favorite.created_at.label("favorite_time"),Favorite.id.label("favorite_id"))
             .join(Favorite,Favorite.news_id == News.id)
             .where(Favorite.user_id == user_id)
             .order_by(Favorite.created_at.desc())
             .offset(offset).limit(page_size))
    result2=await db.execute(stmt2)
    rows=result2.all()
    return rows,total


async def clear_favorite(db:AsyncSession, user_id:int):
    stmt=delete(Favorite).where(Favorite.user_id == user_id)
    result=await db.execute(stmt)
    await db.commit()
    return result.rowcount  or 0