from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict

from schemas.base import NewsItemBase


class FavoriteCheckRequest(BaseModel):
    isfavorite: bool=Field(...,alias="isFavorite")

class Add_favorite_base(BaseModel):
    news_id:int=Field(...,alias="newsId")

#规划两个类，一个是新闻模型类+收藏的模型类
class    FavoritenewsitemBase(NewsItemBase):
    favorite_id: int=Field(...,alias="favoriteId")
    favorite_time:datetime=Field(...,alias="favoriteTime")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True,
    )



class get_favorites(BaseModel):
    list:list[FavoritenewsitemBase]
    total:int
    has_more:bool=Field(...,alias="hasMore")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True,
    )


