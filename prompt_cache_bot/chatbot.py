import time

from langchain_ollama import ChatOllama

from cache import PromptCache
from config import CACHE_TTL
from config import MODEL_NAME


llm = ChatOllama(
    model=MODEL_NAME,
    temperature=0
)

cache = PromptCache()


print("Prompt Cache Chatbot Started")
print()


while True:

    user = input("You : ")

    if user.lower() == "exit":
        break


    # Start latency timer
    start_time = time.perf_counter()


    cached_response = cache.get(user)


    if cached_response:

        end_time = time.perf_counter()

        latency = end_time - start_time


        print("\nCACHE HIT")
        print("Bot :", cached_response)

        print(
            f"⏱️ Latency: {latency:.4f} seconds"
        )

        print()

        continue


    print("\nCACHE MISS")


    # Call LLM
    response = llm.invoke(user)

    answer = response.content



    # Store response in cache
    cache.set(
        prompt=user,
        response=answer,
        ttl=CACHE_TTL
    )


    end_time = time.perf_counter()

    latency = end_time - start_time



    print("Bot :", answer)

    print(
        f"⏱️ Latency: {latency:.4f} seconds"
    )

    print()