# Semantic Cache Chatbot with FAISS and LLM Latency Tracking

## Overview

This project implements a chatbot using **Semantic Caching**.

Unlike traditional prompt caching, where only exact matches are cached, semantic caching uses **embeddings and similarity search** to identify queries with similar meanings.

The chatbot first converts the user query into an embedding vector and searches previously stored queries using FAISS.

If a similar query exists, the chatbot returns the cached response instead of calling the LLM.

The main objectives of this project are:

- Understand semantic caching
- Reduce LLM response latency
- Use embeddings for similarity search
- Measure cache hit and cache miss performance

---

# Architecture

```
                    User Query
                        |
                        v
                Generate Embedding
                        |
                        v
              FAISS Similarity Search
                        |
              +---------+---------+
              |                   |
        Similar Query          No Match
              |                   |
              v                   v
    Semantic Cache Hit       Cache Miss
              |                   |
              v                   v
       Return Cached          Call LLM
        Response                  |
                                  v
                            Generate Answer
                                  |
                                  v
                         Store Query + Response
                         in Semantic Cache
```

---

# Tech Stack

| Technology | Purpose |
|------------|---------|
| Python | Application development |
| LangChain | LLM integration |
| Ollama | Local LLM execution |
| Llama 3.2 | Language model |
| FAISS | Vector similarity search |
| Embeddings | Query similarity matching |

---

# How Semantic Cache Works

## Traditional Prompt Cache

Prompt caching uses exact matching.

Example:

Stored:

```
what is AI
```

New query:

```
what is AI
```

Result:

```
CACHE HIT
```

But:

```
Explain artificial intelligence
```

will produce:

```
CACHE MISS
```

because the text is different.

---

# Semantic Cache

Semantic caching understands the meaning of queries.

Example:

Stored query:

```
hello
```

New query:

```
hey
```

The embedding model converts both queries into vectors:

```
hello
      |
      v
[0.23, 0.45, 0.76...]

hey
      |
      v
[0.21, 0.44, 0.72...]
```

FAISS calculates similarity between vectors.

If similarity is above the threshold:

```
Semantic Cache HIT
```

Otherwise:

```
CACHE MISS
```

---

# Execution Flow

## Step 1: User Sends Query

Example:

```
You: hello
```

---

## Step 2: Generate Embedding

The query is converted into a numerical vector.

Example:

```
hello

↓

[0.231, 0.554, 0.921....]
```

---

## Step 3: Search FAISS Index

FAISS compares the query vector with stored vectors.

Example:

```
FAISS distance:
0.3365777
```

Lower distance means higher similarity.

---

## Step 4: Cache Decision

Two possible cases:

### Similar Query Found

```
SEMANTIC CACHE HIT
```

Return previous answer.

---

### No Similar Query Found

```
CACHE MISS
```

Call LLM and store the response.

---

# Experiment Setup

## Model

```
Model: Llama 3.2
Provider: Ollama
Temperature: 0
```

## Vector Database

```
FAISS
```

## Cache Type

```
Semantic Cache
```

---

# Experiment Results

## Test 1: New Query

Input:

```
You: hello
```

Output:

```
CACHE MISS

Bot:
Hello! How can I assist you today?

Latency:
5.7130 seconds
```

Explanation:

- Query was not present in semantic cache.
- LLM generated a new response.
- Response was stored.

---

## Test 2: Another New Query

Input:

```
You: my name is nouman
```

Output:

```
FAISS distance:
0.95118773

CACHE MISS

Bot:
Hello Nouman! It's nice to meet you...

Latency:
2.4351 seconds
```

Explanation:

- FAISS searched existing vectors.
- Similarity was below threshold.
- LLM was called.

---

## Test 3: Similar Query

Input:

```
You: hey
```

Output:

```
FAISS distance:
0.3365777

SEMANTIC CACHE HIT

Bot:
Hello! How can I assist you today?

Latency:
0.0440 seconds
```

Explanation:

The system understood:

```
hello
```

and

```
hey
```

have similar meanings.

The cached response was reused.

---

## Test 4: Similar Personal Query

Input:

```
You: myself nouman
```

Output:

```
FAISS distance:
0.36802536

SEMANTIC CACHE HIT

Bot:
Hello Nouman! It's nice to meet you...

Latency:
0.0462 seconds
```

Explanation:

The system matched:

```
my name is nouman
```

with:

```
myself nouman
```

because both have similar semantic meaning.

---

# Latency Comparison

| Query | Cache Status | FAISS Distance | Latency |
|-|-|-|-|
| hello | CACHE MISS | - | 5.7130 sec |
| my name is nouman | CACHE MISS | 0.95118773 | 2.4351 sec |
| hey | SEMANTIC CACHE HIT | 0.3365777 | 0.0440 sec |
| myself nouman | SEMANTIC CACHE HIT | 0.36802536 | 0.0462 sec |

---

# Performance Analysis

## Cache Miss

Example:

```
hello
```

Latency:

```
5.7130 seconds
```

Reason:

The system performs:

```
User Query
    |
    v
Embedding Generation
    |
    v
FAISS Search
    |
    v
No Match
    |
    v
LLM Generation
    |
    v
Store Cache
```

---

## Semantic Cache Hit

Example:

```
hey
```

Latency:

```
0.0440 seconds
```

Reason:

The system performs:

```
User Query
    |
    v
Embedding Generation
    |
    v
FAISS Similarity Search
    |
    v
Return Cached Answer
```

No LLM call is required.

---

# Benefits of Semantic Cache

## 1. Lower Latency

Without cache:

```
2-10+ seconds
```

With semantic cache:

```
milliseconds
```

---

## 2. Reduced LLM Calls

Without caching:

```
Every query → LLM
```

With semantic caching:

```
Similar queries → Cached Response
```

---

## 3. Better User Experience

Users receive faster responses for repeated or similar questions.

---

# Current Limitations

## 1. Similarity Threshold

Semantic cache depends on the FAISS distance threshold.

Example:

```
Distance < threshold

        |
        v

Cache Hit
```

Wrong threshold can cause:

- False cache hits
- False cache misses

---

## 2. Cache Freshness

Old responses may become outdated.

Solution:

- TTL
- Cache invalidation strategies

---

## 3. Embedding Cost

Every query requires embedding generation.

For large systems, embedding generation should also be optimized.

---

# Future Improvements

## Redis Vector Search

Replace local FAISS with production vector storage:

```
User Query

    |
    v

Embedding

    |
    v

Redis Vector Database

    |
    v

Similarity Search
```

---

## Add TTL Support

Example:

```
Cache Entry

Created:
10:00 AM

Expires:
11:00 AM
```

---

## Add Metadata Tracking

Store:

```json
{
    "query": "hello",
    "response": "Hello!",
    "similarity_score": 0.95,
    "latency": 0.04,
    "model": "llama3.2"
}
```

---

## Monitoring

Integrate:

- LangSmith
- Prometheus
- Grafana

Track:

- Cache hit rate
- Latency improvement
- Token savings
- LLM cost reduction

---

# Key Learnings

Through this project:

- Implemented semantic caching for LLM applications
- Learned embedding-based similarity search
- Used FAISS for vector retrieval
- Compared cache hit and cache miss latency
- Reduced unnecessary LLM calls

---

# Conclusion

Semantic caching improves LLM application performance by understanding the meaning behind user queries.

Experiment results:

```
CACHE MISS:

2 - 6 seconds


SEMANTIC CACHE HIT:

0.04 seconds
```

Semantic caching provides:

✅ Faster responses  
✅ Reduced LLM inference cost  
✅ Better scalability  
✅ Improved user experience  

The next step is building a production-ready version using:

```
Redis Vector Search
+
TTL Strategies
+
LangSmith Monitoring
+
Evaluation Metrics
```