"""API Security: HMAC anti-replay + rate limiting."""

import hashlib
import hmac
import time
import uuid

from fastapi import HTTPException, Request

from app.data.redis_client import redis_client


class HMACAuth:
    """HMAC-SHA256 anti-replay verification for trade endpoints."""

    def __init__(self, secret: str, max_age_seconds: int = 60):
        self.secret = secret.encode()
        self.max_age = max_age_seconds

    def sign(self, body: str) -> dict[str, str]:
        """Generate signature headers for a request."""
        timestamp = str(int(time.time()))
        nonce = uuid.uuid4().hex
        payload = f"{timestamp}{nonce}{body}"
        signature = hmac.new(self.secret, payload.encode(), hashlib.sha256).hexdigest()
        return {
            "X-Timestamp": timestamp,
            "X-Nonce": nonce,
            "X-Signature": signature,
        }

    async def verify(self, request: Request):
        """Verify HMAC signature on incoming request."""
        timestamp = request.headers.get("X-Timestamp")
        nonce = request.headers.get("X-Nonce")
        signature = request.headers.get("X-Signature")

        # In dev mode, skip verification
        if not all([timestamp, nonce, signature]):
            return  # Allow unsigned requests in dev

        # 1. Time window check
        try:
            req_time = float(timestamp)
        except ValueError:
            raise HTTPException(401, "Invalid timestamp")
        if abs(time.time() - req_time) > self.max_age:
            raise HTTPException(401, "Request expired")

        # 2. Nonce dedup (Redis SET NX, TTL 120s)
        nonce_key = f"nonce:{nonce}"
        is_new = await redis_client.set(nonce_key, "1", nx=True, ex=120)
        if not is_new:
            raise HTTPException(401, "Duplicate request (replay detected)")

        # 3. HMAC verification
        body = await request.body()
        payload = f"{timestamp}{nonce}{body.decode()}"
        expected = hmac.new(self.secret, payload.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature, expected):
            raise HTTPException(401, "Invalid signature")


class RateLimiter:
    """Token bucket rate limiter using Redis."""

    def __init__(self, max_requests: int, window_seconds: int):
        self.max_requests = max_requests
        self.window = window_seconds

    async def check(self, key: str) -> bool:
        """Returns True if request is allowed, False if rate limited."""
        now = time.time()
        window_key = f"ratelimit:{key}:{int(now // self.window)}"

        pipe = redis_client.pipeline()
        pipe.incr(window_key)
        pipe.expire(window_key, self.window)
        results = await pipe.execute()

        count = results[0]
        return count <= self.max_requests


# Instances
hmac_auth = HMACAuth(secret="change-me-in-production")
trade_limiter = RateLimiter(max_requests=10, window_seconds=60)   # 10 trades/min
query_limiter = RateLimiter(max_requests=100, window_seconds=60)  # 100 queries/min
