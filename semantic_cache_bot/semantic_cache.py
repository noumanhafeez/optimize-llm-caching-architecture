from embedding import EmbeddingModel
from vector_store import FAISSStore



class SemanticCache:


    def __init__(self):

        self.embedding = EmbeddingModel()


        test_vector = self.embedding.create_embedding("hello")


        dimension = len(test_vector)


        self.store = FAISSStore(dimension)



    def get(self, query):


        vector = self.embedding.create_embedding(query)


        result = self.store.search(vector)


        if result is None:
            return None



        distance, data = result


        print("FAISS distance:", distance)


        if distance < 0.4:

            return data


        return None



    def set(self, query, answer):

        vector = self.embedding.create_embedding(query)


        self.store.add(vector,
            {
                "query":query,
                "answer":answer
            }
        )