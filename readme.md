# ⚡ Caching in LLM Systems

![status](https://img.shields.io/badge/status-learning%20notes-F2A93B?style=flat-square)
![topic](https://img.shields.io/badge/topic-LLM%20systems%20design-5B7FDE?style=flat-square)
![focus](https://img.shields.io/badge/focus-Prompt%20%26%20Semantic%20Cache-2FBF71?style=flat-square)

A set of notes on why production LLM applications cache aggressively, and how the two
most common layers — **Prompt Cache** and **Semantic Cache** — actually work.

---

## The problem

Every request to an LLM costs compute, adds latency, and costs money — even when
someone has already asked the exact same thing.

<p align="center">
  <img src="assets/01-why-caching.svg" width="800" alt="Without caching every request re-runs the LLM; with caching, only the first request does">
</p>

Imagine 10,000 users asking *“What is Machine Learning?”* Without a cache, the model
generates the same answer 10,000 times, burning:

- GPU memory
- Compute
- Money
- Time

Instead, the **first** response is stored. Every request after that is served from
cache — cutting latency from seconds to milliseconds.

## The cache layers

Production systems stack several caches, each solving a different part of the problem:

| Cache Type | Purpose |
|---|---|
| **Prompt Cache** | Exact prompt matching |
| **Semantic Cache** | Similar question matching |
| KV Cache | Reuse transformer attention states during generation |
| Prefix Cache | Reuse common prompt prefixes |
| Embedding Cache | Avoid recomputing embeddings |
| Retrieval Cache | Cache RAG retrieval results |
| Tool Cache | Cache external API / tool responses |

This repo focuses on the two used in almost every chatbot: **Prompt Cache** and
**Semantic Cache**.

---

# 🎬 Demo of Hybrid Cache Bot

<p align="center">
  <img src="assets/prototype.gif" width="850" alt="Hybrid Cache Bot Demo">
</p>

The demo shows the complete request lifecycle of the **Hybrid Cache Architecture**.

Instead of sending every user request directly to the LLM, the system intelligently
checks multiple cache layers and only performs expensive LLM inference when required.


---

## 1. Prompt Cache — exact match

Stores the exact prompt and its response. If the identical prompt comes back, the
cached response is returned without touching the LLM.

<p align="center">
  <img src="assets/02-prompt-cache-flow.svg" width="800" alt="Prompt cache flow: exact key lookup, hit returns instantly, miss calls the LLM and stores the result">
</p>

**Best for:** FAQs and repeated prompts. **Limitation:** it doesn't understand
paraphrasing — one different word means a cache miss.

## 2. Semantic Cache — meaning match

Stores the *meaning* of a query as an embedding instead of its literal text. A new
query that's similar enough to a cached one — even if worded differently — reuses the
cached answer.

<p align="center">
  <img src="assets/03-semantic-cache-flow.svg" width="800" alt="Semantic cache flow: embed the query, run a vector similarity search, hit above threshold returns the cached response">
</p>

**Best for:** chatbots, assistants, search. **Trade-off:** needs an embedding model and
a vector index (FAISS / Redis / Milvus), so it's slightly slower and costlier than a
plain key lookup — but far cheaper than an LLM call.

### Prompt Cache vs Semantic Cache

| Feature | Prompt Cache | Semantic Cache |
|---|---|---|
| Matching | Exact text | Meaning |
| Speed | Very fast | Fast |
| Embedding required | No | Yes |
| Handles paraphrases | No | Yes |
| Cost | Very low | Slightly higher |
| Best use case | FAQs, repeated prompts | Chatbots, assistants, search |

---

## Time-to-live (TTL)

TTL controls how long a cached entry stays valid before the next request forces a
fresh LLM call and a cache refresh.

<p align="center">
  <img src="assets/05-ttl-strategies.svg" width="800" alt="Five TTL strategies animated: fixed, sliding, adaptive, no-TTL, and refresh-ahead">
</p>

| Strategy | Description | Example use cases |
|---|---|---|
| Fixed TTL | Same expiration for every entry | Documentation, FAQs |
| Sliding TTL | TTL resets on each access | Frequently accessed conversations |
| Adaptive TTL | TTL varies with data freshness | News, stock prices |
| No TTL (manual invalidation) | Cache persists until explicitly cleared | Static reference data |
| Refresh-ahead | Refresh before expiration | High-traffic applications |

## Cache eviction

When the cache fills up, something has to go. LRU, LFU, and FIFO just disagree on
what "least valuable" means:

<p align="center">
  <img src="assets/06-cache-eviction.svg" width="800" alt="LRU, LFU, and FIFO eviction animated: a new entry F arrives and each policy evicts a different slot">
</p>

| Policy | Description |
|---|---|
| **LRU** (Least Recently Used) | Remove entries not accessed recently |
| **LFU** (Least Frequently Used) | Remove entries accessed the fewest times |
| **FIFO** (First In, First Out) | Remove the oldest entries first |

---

## Putting it together: production architecture

A real request tries the cheapest layer first, and only reaches the LLM when nothing
else matches.

<p align="center">
  <img src="assets/04-architecture.svg" width="800" alt="Production architecture: API to Prompt Cache to Semantic Cache to LLM, storing results back into both caches">
</p>

```
User → API/FastAPI → Prompt Cache (Redis)
                          │
                 hit ─────┴───── miss
                  │                │
          Return Response   Semantic Cache
                                   │
                          similar ─┴─ not similar
                             │            │
                     Return Response     LLM
                                          │
                                Store in both caches
                                          │
                                   Return Answer
```

---

## Implementation: Hybrid Cache Bot

The notes above describe the theory; this section documents the actual implementation
in this repo — the `HybridCache` system, its API surface, and the supporting
infrastructure around it.

### `HybridCache` orchestrator

The core of the implementation is a `HybridCache` class that resolves every incoming
prompt by walking the layers in order:

1. **Prompt Cache (Redis)** — exact match lookup first.
2. **Semantic Cache (FAISS + embeddings)** — similarity search if there's no exact hit.
3. **LLM fallback** — only called when neither cache layer resolves the prompt.

Each prompt is normalized before lookup, and every call returns a structured response
that includes which layer served the answer (`source`) along with per-layer latency,
so you can see exactly where time was spent on any given request.

### Cache layers

- **`PromptCache`** — Redis-backed exact prompt-answer lookups, with latency tracking
  and error handling built in.
- **`SemanticCache`** — FAISS + Ollama embeddings for approximate semantic matches.
  Includes similarity thresholding, index persistence across restarts, and detailed
  logging of match scores.

### API and application interface

- **`api.py`** — a FastAPI app exposing:
  - a chat endpoint that runs prompts through the hybrid cache stack
  - a health check endpoint
  - a metrics endpoint
  - a served frontend
  
  CORS is configured so the frontend can call the API directly.
- **`app.py`** — a CLI-based interactive app for manually exercising the hybrid cache
  stack without going through the API.

### Observability and metrics

A `CacheMetrics` class tracks cache hits/misses, LLM call counts, errors, per-component
latency, and uptime. Metrics are available both programmatically (for the `/metrics`
endpoint) and via a CLI report for local debugging.

### Configuration and utilities

- A central configuration module holds model names, Redis/FAISS connection settings,
  and cache parameters, with environment-variable overrides where available.
- Utility modules handle prompt normalization and timing, shared across the cache
  layers and the API.
- A placeholder has been added for future **LangSmith** tracing integration.

---

### Notes

These are my own learning notes on LLM caching strategies, written up while studying
production LLM system design. Diagrams are animated SVGs — GitHub renders them inline,
so the flow (not just the boxes) is visible directly in this README.