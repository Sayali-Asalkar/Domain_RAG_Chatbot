import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


def create_vector_store(chunks):

    texts = [chunk["text"] for chunk in chunks]

    # Generate normalized embeddings
    embeddings = model.encode(
        texts,
        normalize_embeddings=True
    )

    embeddings = np.array(embeddings, dtype="float32")

    dimension = embeddings.shape[1]

    # Create cosine similarity index
    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    return index, chunks

def search_vector_store(query, index, chunks, top_k=3):

    # Generate normalized query embedding
    query_embedding = model.encode(
        [query],
        normalize_embeddings=True
    )

    query_embedding = np.array(
        query_embedding,
        dtype="float32"
    )

    # Search similar chunks
    scores, indices = index.search(query_embedding, top_k)

    results = []

    for score, idx in zip(scores[0], indices[0]):

        if idx != -1:

            result = chunks[idx].copy()

            # Store similarity score
            result["similarity"] = float(score)

            results.append(result)

    return results