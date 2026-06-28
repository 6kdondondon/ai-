
from fastapi import APIRouter, HTTPException
from fastapi.params import Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from crud import news
from models.news import Category
from config.db_config import get_db
#创建APIRouter 实例
router = APIRouter(prefix="/api/news", tags=["news"])


#接口实现流程
#1.模块化路由->API接口规范文档
#2.定义模型类->数据库表(数据库设计文档)
#3.在curd文件夹里面创建文件，封装数据库的方法
#4.在路由处理函数里调用curd封装好的方法，响应结果
@router.get("/categories")
async def get_categories(skip: int = 0, limit: int = 100,db:AsyncSession=Depends(get_db)):
    #先获取数据库里新闻分类数据->先定义模型类->封装查询数据的方法
    categories=await news.get_categories(db, skip, limit)
    return {
        "code":200,
        "status":"获取新闻分类成功",
        "data":categories }


#获取新闻列表
@router.get("/list")
async def get_news_list(db:AsyncSession=Depends(get_db),
                        category_id:int=Query(alias="categoryId"),
                        page: int = Query(default=1,comment="页码"),
                        page_size:int = Query(default=10, alias="pageSize",le=100)):
    offset = (page-1)*page_size
    list=await news.get_news_list(db, category_id, offset, page_size)
    total = await news.get_news_count(db, category_id)
    hasmore=(len(list) + offset)< total
    return{
        "code":200,
        "message":"获取新闻列表成功",#必须加上，不加上会疯狂循环
        "data":{
        "list" : list,
        "total": total,
        "hasMore":hasmore
        }
    }


#获取新闻详情
@router.get("/detail")
async def get_news_detail(news_id:int=Query(alias="id"),db:AsyncSession=Depends(get_db)):
    news_detail=await news.get_news_details(db, news_id)
    if not news_detail:
        raise HTTPException(status_code=404,detail="新闻不存在")

    news_res = await news.increase_news_views(db,news_detail.id)
    if not news_res:
        raise  HTTPException(status_code="404",detail="新闻不存在")
    related_news = await news.get_related_news(db,news_detail.category_id ,news_detail.id)
    return {
      "code": 200,
      "message": "success",
      "data": {
        "id": news_detail.id,
        "title": news_detail.title,
        "content": news_detail.content,
        "image": news_detail.image,
        "author": news_detail.author,
        "publishTime": news_detail.publish_time,
        "categoryId": news_detail.category_id,
        "views": news_detail.views,
        "relatedNews":related_news ,
      }
    }