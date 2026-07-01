
from typing import Any
import json
import redis.asyncio as redis


REDIS_HOST="localhost"
REDIS_PORT = 6379
REDIS_DB=0


redis_client=redis.Redis(
    host=REDIS_HOST,#redis服务器的主机地址
    port=REDIS_PORT,#redis端口号
    db=REDIS_DB,#redis数据库编号
    decode_responses=True#是否把字节数据解码为字符串
)
#读取：字符串
async def get_cache(key:str):
    data=redis_client.get(key)
    try:
        return data
    except Exception as e:
        print(f"获取缓存失败{e}")
        return None

#读取:字典或列表
async def get_JSon_cache(key:str):

    try:
        data=redis_client.get(key)
        if data:
            return json.loads(data)
        return None
    except Exception as e:
        print(f"获取json缓存失败:{e}")
        return None


async def set_cache(key:str,expire:int,value:Any):
    try:
        if isinstance(value,(dict,list)):
            value=json.dumps(value,ensure_ascii=False)#中文正常保存
        await redis_client.setex(key,expire,value)
        return True
    except Exception as e:
        print(f"设置缓存失败:{e}")
        return False

