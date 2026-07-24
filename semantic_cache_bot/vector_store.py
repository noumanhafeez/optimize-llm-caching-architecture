import faiss
import numpy as np



class FAISSStore:


    def __init__(self, dimension):

        self.dimension = dimension


        self.index = faiss.IndexFlatL2(dimension)


        self.documents = []



    def add(self, vector, data):

        vector = np.array([vector], dtype="float32")


        self.index.add(vector)


        self.documents.append(data)



    def search(self, vector, k=1):

        if self.index.ntotal == 0:
            return None

        vector = np.array([vector], dtype="float32")


        distance, position = self.index.search(vector, k)


        return (distance[0][0], self.documents[position[0][0]])