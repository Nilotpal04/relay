import logging

from fastapi import HTTPException, Request, status
from redis.exceptions import RedisError

logger = logging.getLogger(__name__)

RATE_LIMIT_SCRIPT = """
local current = redis.call("INCR", KEYS[1])

if current == 1 then
    redis.call("EXPIRE", KEYS[1], ARGV[1])
end

local ttl = redis.call("TTL", KEYS[1])

return {current, ttl}
"""

def rate_limit(
    limit: int,
    window_seconds: int,
    scope: str,
):
    async def limiter(request: Request) -> None:

        client_ip = (
            request.client.host
            if request.client
            else "unknown"
        )

        key = f"relay:rate_limit:{scope}:{client_ip}"

        redis = request.app.state.redis

        try:
            result = await redis.eval(
                RATE_LIMIT_SCRIPT,
                1,
                key,
                window_seconds,
            )

        except RedisError:
            logger.exception(
                "Redis rate limiter unavailable | scope=%s",
                scope,
            )

            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Rate limiting service temporarily unavailable.",
            )

        request_count = int(result[0])
        remaining_seconds = max(int(result[1]), 1)

        if request_count > limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many requests. Please try again later.",
                headers={
                    "Retry-After": str(remaining_seconds),
                },
            )

    return limiter
