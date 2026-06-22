from fastapi import  APIRouter, HTTPException, Request,Depends
from app.ratelimiting.leakybucket import LeakyBucket

bucket=LeakyBucket(capacity=5,leak_rate=1.0)

def users_rate_limit(request:Request):
    client_ip=request.client.host

    if not bucket.allow_request(client_ip):
        raise   HTTPException(
            status_code=429,
            detail="Rate limit exceeded"
            )

router= APIRouter(
    prefix="/users",
    tags=["Users"],
    dependencies=[Depends(users_rate_limit)]
)

@router.get("/users")
def get_users():
    return {"message":["sahil","vardh","akash"]}

@router.get("/{user_id}")
def get_user(user_id:int):
    return {"user_id":user_id}
