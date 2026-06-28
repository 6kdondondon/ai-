from fastapi import HTTPException
from fastapi.params import Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from config.db_config import get_db
from crud import users

#验证token的步骤在curd的get_user_token中,其中定义的token是没办法自己输入的,在这个地方把前端请求中的请求体中的token转化成常用的格式
#就需要Header函数
async def get_current_user(authorization:str=Header(...,alias="Authorization"),
                           db: AsyncSession=Depends(get_db)):
    #用空格分开后。前面是bearer,后面是token,所以用数组一
    #此处前端没有使用标准格式，而是直接传入了裸token,直接删掉下标后端会报错，所以用if判断来兼容
    # 容错逻辑：如果包含空格且以 Bearer 开头，取第二部分；否则直接把整个字符串当 token
    if " " in authorization and authorization.split(" ")[0].lower() == "bearer":
        str = authorization.split(" ")[1]
    else:
        # 兼容前端直接传裸 token 的情况
        str = authorization
    user=await users.get_user_token(db,str)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="无效的令牌或已经过期")
    return user