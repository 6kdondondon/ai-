from datetime import datetime, timedelta
import uuid

from fastapi import Depends
from pandas.core.computation.expressions import where
from sqlalchemy import  select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.functions import user

from schemas.users import UserRequest
from models.users import User, UserToken
from utils import security
from utils.security import get_hash_password

async def get_users(db: AsyncSession,
                    username: str,
                    ):
    stmt=select(User).where(User.username == username)
    result=await db.execute(stmt)
    return result.scalar_one_or_none()



async def create_user(db: AsyncSession,ur1: UserRequest):
    get_hashed_password=security.get_hash_password(ur1.password)
    result=User(username=ur1.username,password=get_hashed_password)
    db.add(result)
    await db.commit()
    await db.refresh(result)
    return result



async def create_token(db: AsyncSession,user_id: int):
    #生成token,设置过期时间->查询当前数据库用户是否有token->有就更新，没有就添加
    token=str(uuid.uuid4())
    expires_at=datetime.now()+timedelta(days=7)
    stmt = select(UserToken).where(UserToken.id == user_id)
    result=await db.execute(stmt)
    user_token=result.scalar_one_or_none()

    if user_token :
        user_token.token=token
        user_token.expires_at=expires_at

    else:
        user_token=UserToken(user_id=user_id,token=token,expires_at=expires_at)
        db.add(user_token)
        await db.commit()

    return token



async def login_user(db: AsyncSession,username: str,password: str):
    user=await get_users(db,username)
    if not user:
        return None
    if not security.verify_password(password,user.password):
        return None
    return user



async def get_user_token(db: AsyncSession,token: str):
    stmt1=select(UserToken).where(UserToken.token == token)
    result1=await db.execute(stmt1)
    verify= result1.scalar_one_or_none()

    if not verify or verify.expires_at < datetime.now():
        return None

    stmt2=select(User).where(User.id == verify.user_id)
    result2=await db.execute(stmt2)
    user=result2.scalar_one_or_none()
    return user



async def change_user_password(db: AsyncSession,user:User,new_password: str,old_password: str):
    result=security.verify_password(old_password,user.password)
    if not result:
        return False
    get_hashed_password=security.get_hash_password(new_password)
    user.password=get_hashed_password
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return True
