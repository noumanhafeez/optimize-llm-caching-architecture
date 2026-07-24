import redis

from config import REDIS_HOST
from config import REDIS_PORT


class PromptCache:

    def __init__(self):

        self.client = redis.Redis(
            host=REDIS_HOST,
            port=REDIS_PORT,
            decode_responses=True
        )

    def get(self, prompt):

        return self.client.get(prompt)

    def set(self, prompt, response, ttl):

        self.client.setex(
            prompt,
            ttl,
            response
        )