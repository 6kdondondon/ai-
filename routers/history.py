from fastapi import APIRouter, Query, HTTPException
from fastapi.params import Depends
from pip._internal.cli import status_codes
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_config import get_db
from crud import history
from crud.history import add_history_view
from schemas.history import history_add_request, HistoryNewsItemResponse, HistoryListResponse
from utils.response import response
from utils.Auth import get_current_user

router = APIRouter(prefix="/api/history",tags=["history"])

@router.post("/add")
async def history_add(news_id:history_add_request,
                      db:AsyncSession=Depends(get_db),
                      user=Depends(get_current_user)):
    result = await add_history_view(db,user.id,news_id.news_id)
    return await response(message="添加成功",data=result)

@router.get("/list")
async def get_history_list(page:int=Query(1,ge=1),
                           page_size:int=Query(10,le=100,alias="pageSize"),
                           db:AsyncSession=Depends(get_db),
                           user=Depends(get_current_user)):

    rows, total = await history.get_history_list(db, user.id, page, page_size)

    has_more = total > page * page_size

    history_list = [HistoryNewsItemResponse.model_validate({
        **news.__dict__,
        "view_time": view_time,
        "history_id": history_id
    }) for news, view_time, history_id in rows]

    data = HistoryListResponse(list=history_list, total=total, hasMore=has_more)
    return  await  response(message="success",data=data)




@router.delete("/delete/{history_id}")
async def history_delete(history_id:int,db:AsyncSession=Depends(get_db),user=Depends(get_current_user)):

    result=await history.get_history_delete(db, history_id,user.id)
    if not result:
        raise HTTPException(status_codes.HTTP_404_NOT_FOUND,detail="历史记录不存在")
    return await response(message="删除成功")


@router.delete("/clear")
async def clear_history(db:AsyncSession=Depends(get_db),
                        user=Depends(get_current_user)):
    result=await history.clear_history_list(db,user.id)
    return await response(message="清空成功")