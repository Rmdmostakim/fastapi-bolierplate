from fastapi import APIRouter, Request, Depends
from app.http.middleware.throttle import throttle
from app.http.controller.ExampleController import ExampleController

router = APIRouter()

# Route-specific throttle: 5 requests per 60 seconds
@router.get("/test", dependencies=[Depends(throttle(limit=5, period=60))])
async def hello(request: Request):
    return {"message": "Hello World"}

router.post("/example/upload")(ExampleController.upload)