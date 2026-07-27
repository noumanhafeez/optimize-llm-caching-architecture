import time
import logging


logger = logging.getLogger(__name__)


class CacheMetrics:

    """
    Central observability metrics collector.

    Tracks:
    - Cache hits/misses
    - LLM calls
    - Errors
    - Component latency
    """


    def __init__(self):

        # Cache statistics

        self.prompt_hits = 0
        self.semantic_hits = 0
        self.cache_misses = 0


        # LLM statistics

        self.llm_calls = 0
        self.errors = 0


        # Latency storage

        self.latency = {
            "redis": [],
            "semantic": [],
            "embedding": [],
            "llm": [],
            "total": []
        }


        self.start_time = time.time()



    # ----------------------
    # Cache Metrics
    # ----------------------

    def report_prompt_hit(self):

        self.prompt_hits += 1



    def report_semantic_hit(self):

        self.semantic_hits += 1



    def report_cache_miss(self):

        self.cache_misses += 1




    # ----------------------
    # LLM Metrics
    # ----------------------

    def report_llm_call(self):

        self.llm_calls += 1



    def report_error(self):

        self.errors += 1




    # ----------------------
    # Latency Metrics
    # ----------------------

    def add_latency(self, component, duration):

        if component not in self.latency:

            logger.warning(
                f"Unknown latency component: {component}"
            )

            return


        self.latency[component].append(duration)



    def average_latency(self, component):

        values = self.latency.get(component, [])


        if not values:

            return 0


        return sum(values) / len(values)



    # ----------------------
    # Report
    # ----------------------

    def get_report(self):


        total_requests = (
            self.prompt_hits +
            self.semantic_hits +
            self.cache_misses
        )


        hit_rate = 0


        if total_requests:

            hit_rate = (
                (self.prompt_hits + self.semantic_hits)
                /
                total_requests
            ) * 100



        return {


            "requests": {

                "total": total_requests,

                "prompt_hits": self.prompt_hits,

                "semantic_hits": self.semantic_hits,

                "cache_misses": self.cache_misses
            },


            "llm": {

                "calls": self.llm_calls,

                "errors": self.errors
            },


            "cache": {

                "hit_rate": round(hit_rate,2)

            },


            "latency": {

                component:
                round(
                    self.average_latency(component),
                    4
                )

                for component in self.latency

            },


            "uptime_seconds":
                round(
                    time.time()-self.start_time,
                    2
                )

        }




    def show(self):

        report=self.get_report()


        print("\n========== CACHE METRICS ==========")


        print(
            "Total Requests:",
            report["requests"]["total"]
        )


        print(
            "Prompt Cache Hits:",
            report["requests"]["prompt_hits"]
        )


        print(
            "Semantic Cache Hits:",
            report["requests"]["semantic_hits"]
        )


        print(
            "Cache Misses:",
            report["requests"]["cache_misses"]
        )


        print(
            "LLM Calls:",
            report["llm"]["calls"]
        )


        print(
            "Errors:",
            report["llm"]["errors"]
        )


        print(
            "Cache Hit Rate:",
            report["cache"]["hit_rate"],
            "%"
        )


        print("\n---------- Latency ----------")


        for component,value in report["latency"].items():

            print(
                f"{component}: {value} sec"
            )


        print(
            "\nUptime:",
            report["uptime_seconds"],
            "sec"
        )


        print("==============================")