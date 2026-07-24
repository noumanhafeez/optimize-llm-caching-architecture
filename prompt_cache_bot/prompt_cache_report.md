# Prompt Cache Chatbot with Redis and Latency Tracking

## Overview

This project implements a simple chatbot using an LLM with **Prompt Caching**.

The chatbot first checks if a user's query already exists in the cache. If the response exists, it returns the cached response instead of calling the LLM.

The main goal of this project is to understand:

- LLM response latency
- Prompt caching
- Redis as a cache storage
- Performance improvement using caching

---

# Architecture

```
                  User Query
                      |
                      v
              Prompt Cache (Redis)
                      |
              +-------+-------+
              |               |
          CACHE HIT        CACHE MISS
              |               |
              v               v
       Return Cached       Call LLM
        Response              |
                              v
                         Generate Answer
                              |
                              v
                       Store in Redis
                              |
                              v
                         Return Response
```

---

# Tech Stack

| Technology | Purpose |
|------------|---------|
| Python | Application development |
| LangChain | LLM integration |
| Ollama | Local LLM execution |
| Llama 3.2 | Language model |
| Redis | Prompt cache storage |

---

# How It Works

## Without Cache

Every user request goes directly to the LLM.

```
User
 |
 v
LLM
 |
 v
Response
```

Problems:

- Higher latency
- More computation
- More LLM calls


---

## With Prompt Cache

The application checks Redis before calling the LLM.

```
User Query
    |
    v
Redis Cache
    |
    |
    +----------------+
    |                |
    v                v

Cache Hit        Cache Miss

Return           Call LLM
Response             |
                     |
                     v
                Store Response
                in Redis
```

---

# Latency Tracking

The chatbot measures the total response time using:

```python
time.perf_counter()
```

Latency includes:

- Redis lookup time
- LLM generation time
- Cache storage time

---

# Experiment Setup

## Model

```
Model: Llama 3.2
Provider: Ollama
Temperature: 0
```

## Cache

```
Database: Redis
Storage: Key-Value
TTL: Enabled
```

---

# Experiment Results

## Cache Hit Example

### Request

```
You: hello
```

### Output

```
CACHE HIT

Bot:
Hello! How can I assist you today?

Latency:
0.0028 seconds
```

---

## Cache Miss Example

### Request

```
You: my name is nouman
```

### Output

```
CACHE MISS

Bot:
Hello Nouman! It's nice to meet you...

Latency:
5.9257 seconds
```

---

# Latency Comparison

| Query | Cache Status | Latency |
|------|-------------|---------|
| hello | CACHE HIT | 0.0028 sec |
| my name is nouman | CACHE MISS | 5.9257 sec |
| my name is nouman | CACHE HIT | 0.0004 sec |
| what is AI | CACHE MISS | 36.9254 sec |
| what is AI | CACHE HIT | 0.0004 sec |
| explain AI | CACHE MISS | 57.0112 sec |

---

# Performance Analysis

## Cache Hit

Example:

```
Query:
what is AI

Latency:
0.0004 seconds
```

Reason:

- No LLM call
- No token generation
- Only Redis lookup


---

## Cache Miss

Example:

```
Query:
explain AI

Latency:
57.0112 seconds
```

Reason:

- Redis lookup failed
- LLM generated a new response
- Response was stored in cache


---

# Speed Improvement

Example:

Query:

```
what is AI
```

First request:

```
CACHE MISS

36.9254 seconds
```

Second request:

```
CACHE HIT

0.0004 seconds
```


Calculation:

```
36.9254 / 0.0004

= 92313x faster
```

The cached response was approximately:

```
92,000 times faster
```

than generating a new response.

---

# Redis Cache Structure

Currently, prompts are stored as Redis keys.

Example:

```
Redis

KEY                         VALUE
------------------------------------------------
hello                       Hello! How can I assist you?

what is AI                  AI is Artificial Intelligence...
```

---

# Current Limitation

The current implementation uses **exact prompt matching**.

Example:

Stored:

```
what is AI
```

New query:

```
what is artificial intelligence
```

Result:

```
CACHE MISS
```

Although both queries have the same meaning.

---

# Future Improvements

## 1. Semantic Cache

Implement embedding-based similarity search.

Architecture:

```
User Query

     |
     v

Generate Embedding

     |
     v

Similarity Search

     |
 +---+---+
 |       |
Match   No Match
 |       |
 v       v

Return  Call LLM
Cache       |
Answer      |
            v
       Store Response
```

Example:

Stored query:

```
what is AI
```

New query:

```
Explain artificial intelligence
```

The system can identify:

```
High similarity
```

and return the cached response.

---

## 2. Better Redis Storage

Store metadata with responses:

```json
{
    "prompt": "what is AI",
    "response": "AI is...",
    "model": "llama3.2",
    "latency": 36.9,
    "timestamp": "2026-07-24"
}
```

---

## 3. Monitoring

Add:

- LangSmith tracing
- Token usage tracking
- Cost monitoring
- Request logging
- Performance dashboards

---

# Key Learnings

Through this project:

- Learned how LLM latency changes with query complexity
- Implemented Redis-based prompt caching
- Measured cache hit vs cache miss latency
- Reduced unnecessary LLM calls
- Improved chatbot response speed

---

# Conclusion

Prompt caching significantly improves LLM application performance.

Experiment results:

```
CACHE MISS:
5 - 57 seconds

CACHE HIT:
0.0003 - 0.0028 seconds
```

Caching provides:

✅ Lower latency  
✅ Reduced LLM computation  
✅ Lower cost  
✅ Better user experience  

The next step is implementing **Semantic Caching with embeddings and vector search** for handling similar queries.