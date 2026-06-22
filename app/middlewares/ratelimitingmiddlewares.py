# middleware.py

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.ratelimiting.tokenbucket import TokenBucket


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)

        # 10 requests burst
        # 1 token added per second
        self.limiter = TokenBucket(
            capacity=10,
            refill_rate=1
        )

    async def dispatch(self, request: Request, call_next):

        client_ip = request.client.host

        if not self.limiter.allow_request(client_ip):
            return JSONResponse(
                status_code=429,
                content={
                    "message": "Rate limit exceeded"
                }
            )

        return await call_next(request)