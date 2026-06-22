from fastapi import APIRouter, Depends, HTTPException,Request
from app.ratelimiting.tokenbucket import TokenBucket

bucket=TokenBucket(capacity=5,refill_rate=1.0 )


def rate_limit_dependency(request:Request):
    client_ip=request.client.host

    if not bucket.allow_request(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded"
            )

router = APIRouter(
    prefix="/products",
    tags=["Products"],
    dependencies=[Depends(rate_limit_dependency)]
)






@router.get("/product",dependencies=[Depends(rate_limit_dependency)])
def get_products(request:Request):
    return {"message":["laptop","mobile","tablet"]}