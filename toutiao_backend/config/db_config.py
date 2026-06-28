
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.ext.asyncio.session import AsyncSession
from sqlalchemy.orm.session import sessionmaker

#创建异步引擎
ASYNC_DATABASE_URI = "mysql+aiomysql://root:yin55555@localhost:3306/news_app?charset=utf8mb4"

async_engine=create_async_engine(
    ASYNC_DATABASE_URI,
    echo=False,
    pool_size=20,
    max_overflow=30,
    connect_args={"connect_timeout": 120},
)
#创建会话类
LocalSessionLocal = sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False)

#依赖项，用于获取数据库对话
async def get_db():
    async with LocalSessionLocal() as session:
        try:
            yield session
            await session.commit()

        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()