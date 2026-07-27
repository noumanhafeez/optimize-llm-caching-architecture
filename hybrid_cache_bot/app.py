import redis

from metrics.cache_metrics import CacheMetrics

from cache.prompt_cache import PromptCache
from cache.semantic_cache import SemanticCache
from cache.hybrid_cache import HybridCache

from langchain_ollama import ChatOllama

from config import *



# Metrics
metrics = CacheMetrics()



# LLM
llm = ChatOllama(model=OLLAMA_CHAT_MODEL, temperature=0)



# Redis
redis_client = redis.Redis(
    host=host,
    port=port_number,
    db=db,
    decode_responses=True
)



# Cache layers

prompt_cache = PromptCache(redis_client, metrics)


semantic_cache = SemanticCache(OLLAMA_EMBED_MODEL, FAISS_PATH, metrics)



cache = HybridCache(
    prompt_cache,
    semantic_cache,
    metrics,
    llm,
    SIMILARITY_THRESHOLD
)



while True:

    query = input("\nYou: ")


    if query.lower() == "exit":
        break


    answer = cache.get(query)


    print("\nAI:", answer)



print("\n")

metrics.show()