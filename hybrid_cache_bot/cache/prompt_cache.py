import logging

from utils.timer import Timer


logger = logging.getLogger(__name__)


class PromptCache:


    def __init__(self, redis_client, metrics):

        self.redis = redis_client
        self.metrics = metrics



    def get(self, key: str):

        timer = Timer()

        try:

            timer.start()

            value = self.redis.get(f"prompt_cache:{key}")

            duration = timer.stop()

            self.metrics.add_latency("redis", duration)

            logger.debug(f"Redis GET latency: {duration:.6f}s")

            return value

        except Exception:

            logger.exception("Redis GET failed")

            return None




    def set(self, key: str, value: str):

        try:

            self.redis.set(f"prompt_cache:{key}", value)

            logger.debug("Prompt cache stored")

        except Exception:

            logger.exception("Redis SET failed")