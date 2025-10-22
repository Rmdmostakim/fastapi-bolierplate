from fastapi import APIRouter, Request, Depends
from app.http.middleware.throttle import throttle

router = APIRouter()

@router.get("/ping")
async def ping(request: Request):
    return {"message": "pong"}

# Route-specific throttle: 5 requests per 60 seconds
@router.get("/hello", dependencies=[Depends(throttle(limit=5, period=60))])
async def hello(request: Request):
    return {"message": "Hello World"}
