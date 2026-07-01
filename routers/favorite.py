from starlette import status
from fastapi import APIRouter, Query, HTTPException
from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from crud import favorite
from config.db_config import get_db
from models.favorite import Favorite
from schemas.favorite import FavoriteCheckRequest, Add_favorite_base, get_favorites
from utils.response import response#from utils import response会报错，注意下，因为utils里面有个文件叫response，避免歧义
from utils.Auth import get_current_user

router = APIRouter(prefix="/api/favorite", tags=["favorite"])
@router.get("/check")
async def check(news_id:int=Query(...,alias="newsId"),
                user=Depends(get_current_user),
                db:AsyncSession=Depends(get_db)):
    favorited=await favorite.is_user_favorite(db,user.id,news_id)
    return await response(message="success",data=FavoriteCheckRequest(isFavorite=favorited))


@router.post("/add")
async def add_favorite(data:Add_favorite_base,#不可以加类型注解，凡是请求体都需要data:pydantic类型
                       #否则如果加等号就会默认把类本身当作默认值（错误）
                       user=Depends(get_current_user),
                       db:AsyncSession=Depends(get_db),
                       ):
    add_favorited=await favorite.add_favorite(db,user.id,data.news_id)
    return  await response(message="success",data=add_favorited)


@router.delete("/remove")
async def remove_favorite( news_id:int=Query(...,alias="newsId"),
                           user=Depends(get_current_user),
                           db:AsyncSession=Depends(get_db)
                           ):
    result=await favorite.delete_user_favorite(db,user.id,news_id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="收藏记录不存在")
    return await response(message="取消收藏成功")

@router.get("/list")
async def get_favorite_list(page: int = Query(1,ge=1),
                            page_size: int = Query(10,le=100),
                            user=Depends(get_current_user),
                            db:AsyncSession=Depends(get_db)):
    rows,total=await favorite.get_favorite_list(db,user.id,page,page_size)
    favorite_list=[{
        **news.__dict__,
        "favorite_time":favorite_time,
        "favorite_id":favorite_id
    }for news,favorite_time,favorite_id in rows]
    has_more=total>page*page_size
    data=get_favorites(list=favorite_list,total=total,hasMore=has_more)
    return await response(message="success",data=data)



@router.delete("/clear")
async def clear_favorite_list(user=Depends(get_current_user)
                              ,db:AsyncSession=Depends(get_db)):
    result=await favorite.clear_favorite(db,user.id)#此行不要忘记加await
    return await response(message=f"成功删除{result}条收藏记录")#此行不要忘记加await