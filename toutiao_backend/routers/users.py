
from fastapi import Depends, HTTPException, APIRouter, status
from fastapi.params import Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from crud import users
from config.db_config import get_db
from models.users import User
from schemas.users import UserRequest, UserInfoResponse, UserAuthResponse, change_user_password_request
from utils.Auth import get_current_user
from utils.response import response

router = APIRouter(prefix="/api/user", tags=["users"])
@router.post("/register")
async def get_users_register(ur1:UserRequest,db:AsyncSession=Depends(get_db)):
    #注册逻辑：验证用户是否存在->注册用户->生成用户token->相应结果
    existing_user = await users.get_users(db,ur1.username)
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户已经存在")
    #数据库操纵的是ORM对象，需要将ORM对象变成pydantic类型
    user = await users.create_user(db,ur1)#ur1是一个整体，没法单独调用其中的username，所以此处应该整体调用ur1

    token = await users.create_token(db,user.id)


    # return {
    #     "code": 200,
    #     "message": "注册成功",
    #     "data": {
    #         "token": "用户访问令牌",
    #         "userInfo": {
    #             "id": user.id,
    #             "username": user.username,
    #             "bio": user.bio,
    #             "avatar": user.avatar
    #         }
    #     }
    # }
    #所有接口响应格式都是统一的
    return_data=users.UserAuthResponse(token=token,user_info=UserInfoResponse.model_validate(user))
    return await response(message="注册成功",data=return_data)

@router.post("/login")
async def login(user_data: UserRequest, db: AsyncSession = Depends(get_db)):
    # 登录逻辑：验证用户是否存在 -> 验证密码 -> 生成 Token  → 响应结果
    user = await users.login_user(db, user_data.username, user_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")
    token = await users.create_token(db, user.id)
    response_data = UserAuthResponse(token=token, user_info=UserInfoResponse.model_validate(user))
    return await response(message="登录成功啦", data=response_data)#你的 response 函数定义为了 async def，
    # 但是在 return response(...) 时，FastAPI 会先等待 response 函数（因为它是一个协程），
    # 但可能因为某些原因没有等待，导致 response_content 是一个协程对象。
    #所以每个return之前都要添加await来保证返回的是



@router.get("/info")
async def get_user_info(db: AsyncSession = Depends(get_db),user:User=Depends(get_current_user)):
    return await response(message="获取用户信息成功",data=UserInfoResponse.model_validate(user))


@router.put("/password")
async def change_password(cupr:change_user_password_request,
                          db: AsyncSession = Depends(get_db),
                          user:User=Depends(get_current_user)):
    res_change_pwd=await users.change_user_password(db,user,cupr.new_password,cupr.old_password)
    if not res_change_pwd:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="修改密码失败")
    return await response(message="用户密码修改成功")