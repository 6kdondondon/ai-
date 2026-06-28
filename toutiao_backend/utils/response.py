import code
#此处是封装所有的响应格式，包括code,message和data,前两个已经设置好了,但是data需要一个更具体的格式，暂时设置为None
from fastapi.encoders import jsonable_encoder
from starlette.responses import JSONResponse


async def response(message:str,data=None):
    cotent={
        "code":200,
        "message":message,
        "data":data
    }
    #保证所有的返回类型都能够变成Json格式数据类型
    return JSONResponse(content=jsonable_encoder(cotent))