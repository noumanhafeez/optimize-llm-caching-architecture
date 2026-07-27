import os
from dotenv import load_dotenv


load_dotenv()



OLLAMA_CHAT_MODEL = "llama3.2"

OLLAMA_EMBED_MODEL = "nomic-embed-text"

REDIS_HOST = "localhost"
REDIS_PORT = 6379
REDIS_DB = 0

SIMILARITY_THRESHOLD = 0.83

# Cache expiration
PROMPT_CACHE_TTL = 86400

FAISS_PATH = "data/faiss"

host = "localhost"
port_number = 6379
db = 0
