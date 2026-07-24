import time

from langchain_ollama import ChatOllama

from semantic_cache import SemanticCache
from config import OLLAMA_CHAT_MODEL


llm = ChatOllama(
    model=OLLAMA_CHAT_MODEL,
    temperature=0
)


cache = SemanticCache()


print("Semantic Cache Chatbot")


while True:

    user = input("\nYou: ")


    if user.lower() == "exit":
        break


    # Start latency timer
    start_time = time.perf_counter()


    cached = cache.get(user)



    if cached:

        end_time = time.perf_counter()

        latency = end_time - start_time


        print("\nSEMANTIC CACHE HIT")

        print("Bot:", cached["answer"])

        print(f"⏱️ Latency: {latency:.4f} seconds")

        continue




    print("\nCACHE MISS")


    # Call LLM
    response = llm.invoke(user)


    answer = response.content



    # Store in semantic cache
    cache.set(user, answer)


    end_time = time.perf_counter()

    latency = end_time - start_time



    print("Bot:", answer)


    print(f"⏱️ Latency: {latency:.4f} seconds")