# Simple Chatbot with LLM Latency Tracking

## Overview

This project implements a basic chatbot using a Large Language Model (LLM).  
The user enters a query, the chatbot sends the query to the LLM, receives the response, and measures the time taken to generate the response.

The main purpose of this project is to understand:

- Basic LLM interaction
- Measuring LLM response latency
- Performance differences between simple and complex queries

---

# Architecture

```
User
 |
 |  User Query
 |
 v
Chatbot Application
 |
 |  Prompt
 |
 v
LLM Model (Ollama)
 |
 |  Generated Response
 |
 v
Chatbot
 |
 |  Measure Latency
 |
 v
User Output
```

---

# Tech Stack

| Technology | Purpose |
|------------|---------|
| Python | Application development |
| LangChain | LLM integration |
| Ollama | Running local LLM |
| Llama 3.2 | Language model |

---

# Project Flow

1. User enters a message.
2. Chatbot sends the message to the LLM.
3. LLM processes the query.
4. LLM generates a response.
5. Application calculates response latency.
6. Response and latency are displayed to the user.

---

# Example Execution

## Query 1

### Input

```
You: hello
```

### Output

```
Bot: Hello! How can I assist you today?

Latency: 1.007 seconds
```

---

## Query 2

### Input

```
You: what is machine learning
```

### Output

```
Bot:
Machine learning (ML) is a subset of artificial intelligence...
...

Latency: 62.979 seconds
```

---

## Query 3

### Input

```
You: hello
```

### Output

```
Bot: Hello! How can I assist you today?

Latency: 1.140 seconds
```

---

# Latency Analysis

## Observations

| Query Type | Latency |
|------------|---------|
| Short query (hello) | ~1 second |
| Long explanation query | ~63 seconds |
| Short query again | ~1 second |

---

# Analysis

From the experiment, we observed:

### 1. Short Queries

Example:

```
hello
```

Response:

```
~1 second
```

Reason:

- Simple token generation
- Less processing required
- Smaller output size


---

### 2. Complex Queries

Example:

```
Explain machine learning
```

Response:

```
~63 seconds
```

Reason:

- Larger response generation
- More output tokens
- More computation required by the LLM

---

# Key Learning

LLM latency depends on:

## 1. Input Length

More tokens in the prompt can increase processing time.

Example:

```
hello
```

requires less computation than:

```
Explain machine learning in detail
```

---

## 2. Output Length

Longer responses require more generation time.

Example:

```
Short answer:
5 tokens

Detailed explanation:
500+ tokens
```

The second response will take more time.

---

## 3. Model Size

Larger models usually provide better responses but require more computation.

Example:

```
Small Model
    |
 Faster response
 Lower latency


Large Model
    |
 Better quality
 Higher latency
```

---

# Future Improvements

This project can be extended with:

## 1. Prompt Caching

Store previous prompts and responses.

Flow:

```
User Query
    |
    v
Check Cache
    |
 +--------+
 |        |
Hit      Miss
 |        |
Return   Call LLM
Answer      |
            |
          Store
          Response
```

Benefits:

- Lower latency
- Reduce LLM calls
- Reduce computation cost


---

## 2. Semantic Cache

Instead of exact matching, find similar queries.

Example:

Previous:

```
What is ML?
```

New:

```
Explain machine learning
```

The system can identify both queries have similar meaning and reuse the previous answer.


---

## 3. Monitoring

Add:

- LangSmith tracing
- Token usage tracking
- Response quality evaluation
- Error monitoring


---

# Conclusion

This project demonstrates a basic LLM-powered chatbot and shows how response latency changes based on query complexity.

The experiment shows that:

- Simple queries return responses quickly.
- Complex queries require more generation time.
- Measuring latency is important for building production-ready LLM applications.

Future versions will include caching strategies such as prompt caching and semantic caching to optimize performance.