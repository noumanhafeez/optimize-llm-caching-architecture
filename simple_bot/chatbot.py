import time
from langchain_ollama import ChatOllama

# Create LLM
llm = ChatOllama(
    model="llama3.2",
    temperature=0
)

print("Chatbot Started")
print("Type 'exit' to quit\n")

while True:
    user = input("You: ")

    if user.lower() == "exit":
        print("Chatbot Closed.")
        break

    # Start timer
    start_time = time.perf_counter()

    # LLM inference
    response = llm.invoke(user)

    # End timer
    end_time = time.perf_counter()

    # Calculate latency
    latency = end_time - start_time

    print(f"\nBot: {response.content}")
    print(f"\n⏱️ Latency: {latency:.3f} seconds\n")