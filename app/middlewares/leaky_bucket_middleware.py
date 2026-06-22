from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.ratelimiting.leakybucket import LeakyBucket


class LeakyBucketMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, capacity: int = 10, leak_rate: float = 1.0, path_prefix: str = "/users"):
        super().__init__(app)
        self.limiter = LeakyBucket(capacity=capacity, leak_rate=leak_rate)
        self.path_prefix = path_prefix

    async def dispatch(self, request: Request, call_next):
        if request.url.path.startswith(self.path_prefix):
            client_ip = request.client.host
            if not self.limiter.allow_request(client_ip):
                return JSONResponse(
                    status_code=429,
                    content={"detail": "Rate limit exceeded"},
                )

        return await call_next(request)
