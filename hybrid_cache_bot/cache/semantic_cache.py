import logging
import os
import time
import numpy as np
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings

logger = logging.getLogger(__name__)

class SemanticCache:

    def __init__(self, embedding_model: str, path: str, metrics):

        self.metrics = metrics
        self.path = path
        os.makedirs(self.path, exist_ok=True)

        self.embeddings = OllamaEmbeddings(model=embedding_model)

        self.vector_store = None

        self.load()


    def load(self):

        index_file = os.path.join(self.path, "index.faiss")

        if os.path.exists(index_file):

            logger.info("Loading existing FAISS index...")

            self.vector_store = FAISS.load_local(
                self.path,
                self.embeddings,
                allow_dangerous_deserialization=True
            )

        else:

            logger.info("No FAISS index found. Starting empty cache.")

            self.vector_store = None


    def save(self):

        if self.vector_store is not None:

            self.vector_store.save_local(self.path)



    def add(self, question: str, answer: str):

        start = time.perf_counter()

        embedding = self.embeddings.embed_query(question)

        duration = time.perf_counter() - start

        self.metrics.add_latency("embedding", duration)

        doc = Document(page_content=question,
            metadata={
                "answer": answer,
                "embedding": embedding,
            }
        )

        if self.vector_store is None:

            self.vector_store = FAISS.from_documents([doc], self.embeddings)

        else:

            self.vector_store.add_documents([doc])

        # Persist immediately
        self.save()

        logger.info("Added new semantic cache entry.")


    @staticmethod
    def cosine_similarity(vec1, vec2):

        vec1 = np.asarray(vec1)
        vec2 = np.asarray(vec2)

        return np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))



    def search(self, question: str, threshold: float = 0.90):

        if self.vector_store is None:

            logger.info("Semantic cache is empty.")

            return None

        # Generate embedding of user query
        query_embedding = self.embeddings.embed_query(question)

        start = time.perf_counter()
        # Retrieve nearest document
        docs = self.vector_store.similarity_search_by_vector(
            embedding=query_embedding,
            k=1
        )

        semantic_time = time.perf_counter() - start

        self.metrics.add_latency("semantic", semantic_time)

        if not docs:

            logger.info("Semantic Cache MISS")

            return None

        cached_doc = docs[0]

        # Generate embedding of stored question
        cached_embedding = cached_doc.metadata.get("embedding")

        if cached_embedding is None:

            logger.warning("Cached document missing embedding metadata; treating as MISS")

            return None

        similarity = self.cosine_similarity(query_embedding, cached_embedding)

        logger.info(f"Cosine Similarity : {similarity:.4f}")

        if similarity >= threshold:

            logger.info("Semantic Cache HIT")

            return cached_doc.metadata["answer"]

        logger.info("Semantic Cache MISS")

        return None