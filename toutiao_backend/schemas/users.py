from pydantic import BaseModel, Field
from typing import Optional,Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints



#请求体参数的定义部分
class UserRequest(BaseModel):
    username: str
    password: str


#我们在此处定义data的数据类型
#基类，里面存放可选的
class UserInfoBase(BaseModel):
    """
    用户信息基础数据模型
    """
    nickname: Optional[Annotated[str, StringConstraints(max_length=50)]] = Field(None, description="昵称")
    avatar: Optional[Annotated[str, StringConstraints(max_length=255)]] = Field(None, description="头像URL")
    gender: Optional[Annotated[str, StringConstraints(max_length=10)]] = Field(None, description="性别")
    bio: Optional[Annotated[str, StringConstraints(max_length=500)]] = Field(None,description="个人简介")


#继承基类，存放id以及username等数据
class UserInfoResponse(UserInfoBase):
    id: int
    username: str
    model_config = ConfigDict(
        from_attributes=True  # 允许从 ORM 对象属性中取值
    )


#data的类型，包含token和剩下的data，剩下的data如上
class UserAuthResponse(BaseModel):
    token: str
    user_info: UserInfoResponse=Field(...,alias="userInfo")

    # 模型类配置
    model_config = ConfigDict(
        populate_by_name=True,  # alias / 字段名兼容
        from_attributes=True  # 允许从 ORM 对象属性中取值
    )

#修改用户密码，请求体参数
class change_user_password_request(BaseModel):
    new_password: str=Field(...,alias="newPassword")
    old_password: str=Field(...,min_length=6,alias="oldPassword")