from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session
from models.news import News
from sqlalchemy import select, update, func, delete

from models.history import History


async def add_history_view(db:AsyncSession,user_id:int,news_id:int):
    stmt=select(History).where(History.user_id == user_id).where(History.news_id == news_id)
    result1=await db.execute(stmt)
    result=result1.scalar_one_or_none()
    if  result:
        result.view_time=datetime.now()
        await db.commit()
        await db.refresh(result)
        return result


    history_item= History(user_id=user_id,news_id=news_id)
    db.add(history_item)
    await db.commit()
    await db.refresh(history_item)
    return history_item


#获取当前用户收藏列表
async def get_history_list(db:AsyncSession,user_id:int,page:int=1,page_size:int=10):
    stmt=select(func.count(History.id)).where(History.user_id == user_id)
    result=await db.execute(stmt)
    total=result.scalar_one()

    offset=page_size*(page-1)
    stmt2=(select(News, History.view_time.label("view_time"), History.id.label("history_id"))
           .join(History,History.news_id==News.id)
           .order_by(History.view_time.desc())
           .offset(offset).limit(page_size))
    result2=await db.execute(stmt2)
    rows=result2.all()
    return rows,total
#删除单条浏览数据
async def get_history_delete(db:AsyncSession,news_id:int,user_id:int):
    stmt=delete(History).where(History.news_id == news_id).where(History.user_id == user_id)
    result=await db.execute(stmt)
    await db.commit()

    return result.rowcount





async def clear_history_list(db:AsyncSession,user_id:int):
    stmt=delete(History).where(History.user_id == user_id)
    result=await db.execute(stmt)
    await db.commit()
    return result.rowcount or 0