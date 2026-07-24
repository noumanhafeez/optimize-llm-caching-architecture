from langchain_ollama import OllamaEmbeddings

from config import OLLAMA_EMBED_MODEL



class EmbeddingModel:


    def __init__(self):

        self.model = OllamaEmbeddings(
            model=OLLAMA_EMBED_MODEL
        )


    def create_embedding(self, text):

        vector = self.model.embed_query(text)

        return vector