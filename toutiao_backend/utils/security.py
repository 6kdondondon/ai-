from passlib.context import CryptContext

# 创建密码上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

#你遇到的问题并不是 passlib 版本低，而是 passlib[bcrypt] 在安装时会自动安装最新版 bcrypt（目前是 4.x）
# 而 passlib==1.7.4 尚未适配 bcrypt>=4.0，因此报错

# 密码加密
def get_hash_password(password: str):
    password=password[:72]
    return pwd_context.hash(password)


# 密码验证: verify 返回值是布尔型
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

