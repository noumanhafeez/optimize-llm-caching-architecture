from utils.timer import Timer
from utils.normalize import normalize_prompt


class HybridCache:


    def __init__(self, prompt_cache, semantic_cache, metrics, llm, threshold):

        self.prompt_cache = prompt_cache

        self.semantic_cache = semantic_cache

        self.metrics = metrics

        self.llm = llm

        self.threshold = threshold


    def get(self, prompt: str) -> dict:

        """
        Resolve a prompt through the cache hierarchy.

        Returns a dict: {"answer": str, "source": str, "latency": float}
        where source is one of "prompt_cache", "semantic_cache", "llm".
        """

        total_timer = Timer()

        total_timer.start()

        key = normalize_prompt(prompt)

        # 1. Prompt Cache

        response = self.prompt_cache.get(key)

        if response:

            self.metrics.report_prompt_hit()

            total = total_timer.stop()

            self.metrics.add_latency("total", total)

            return {
                "answer": response,
                "source": "prompt_cache",
                "latency": total,
            }

        # 2. Semantic Cache

        response = self.semantic_cache.search(key, self.threshold)

        if response:

            self.metrics.report_semantic_hit()

            total = total_timer.stop()

            self.metrics.add_latency("total", total)

            return {
                "answer": response,
                "source": "semantic_cache",
                "latency": total,
            }

        # 3. Cache Miss

        self.metrics.report_cache_miss()

        # 4. LLM

        llm_timer = Timer()

        llm_timer.start()

        try:

            result = self.llm.invoke(prompt)

            answer = result.content

            self.metrics.report_llm_call()

        except Exception:

            self.metrics.report_error()

            raise

        finally:

            llm_time = llm_timer.stop()

        self.metrics.add_latency("llm", llm_time)

        # 5. Store Result

        self.prompt_cache.set(key, answer)

        self.semantic_cache.add(key, answer)

        total = total_timer.stop()

        self.metrics.add_latency("total", total)

        return {
            "answer": answer,
            "source": "llm",
            "latency": total,
        }