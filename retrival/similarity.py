
import numpy as np


# Calculate cosine similarity between two vectors
def cosine_similarity(vector_a, vector_b):

    vector_a = np.asarray(vector_a, dtype=np.float64)
    vector_b = np.asarray(vector_b, dtype=np.float64)

    if vector_a.ndim != 1 or vector_b.ndim != 1:

        raise ValueError(
            "Inputs must be one-dimensional vectors."
        )

    if vector_a.shape != vector_b.shape:

        raise ValueError(
            "Vectors must have the same dimensions."
        )

    if not np.isfinite(vector_a).all() or not np.isfinite(vector_b).all():

        raise ValueError(
            "Vectors must contain finite values."
        )

    dot_product = np.dot(vector_a, vector_b)

    magnitude_a = np.linalg.norm(vector_a)
    magnitude_b = np.linalg.norm(vector_b)

    if magnitude_a == 0 or magnitude_b == 0:

        raise ValueError(
            "Cosine similarity is undefined for zero vectors."
        )

    similarity = dot_product / (
        magnitude_a * magnitude_b
    )

    return float(np.clip(similarity, -1.0, 1.0))


# Compare a normalized query against normalized embeddings
def calculate_similarity_scores(
    query_embedding,
    document_embeddings
):

    query_embedding = np.asarray(query_embedding)

    document_embeddings = np.asarray(
        document_embeddings
    )

    if query_embedding.ndim != 1:

        raise ValueError(
            "Query embedding must be a vector."
        )

    if document_embeddings.ndim != 2:

        raise ValueError(
            "Document embeddings must be a matrix."
        )

    if document_embeddings.shape[1] != query_embedding.shape[0]:

        raise ValueError(
            "Embedding dimensions do not match."
        )

    if not np.allclose(
        np.linalg.norm(query_embedding),
        1.0,
        atol=1e-5
    ):

        raise ValueError(
            "Query embedding must be normalized."
        )

    if not np.allclose(
        np.linalg.norm(document_embeddings, axis=1),
        1.0,
        atol=1e-5
    ):

        raise ValueError(
            "Document embeddings must be normalized."
        )

    scores = document_embeddings @ query_embedding

    return np.clip(scores, -1.0, 1.0)


# Independent testing
if __name__ == "__main__":

    a = [1, 0]
    b = [1, 0]
    c = [0, 1]
    d = [-1, 0]

    print("Identical vectors:", cosine_similarity(a, b))

    print("Perpendicular vectors:", cosine_similarity(a, c))

    print("Opposite vectors:", cosine_similarity(a, d))
