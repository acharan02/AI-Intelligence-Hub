import numpy as np

from embedding_generator import load_embedding_model

from similarity import (
    cosine_similarity,
    calculate_similarity_scores
)

sentences = [
    "Artificial intelligence helps doctors diagnose diseases.",
    "Machine learning assists physicians in detecting illnesses.",
    "Football players are preparing for a tournament.",
    "AI is used to improve medical diagnosis."
]

model = load_embedding_model()

embeddings = model.encode(
    sentences,
    convert_to_numpy=True,
    normalize_embeddings=True
)

print("Embedding shape:", embeddings.shape)

for index in range(1, len(sentences)):

    score = cosine_similarity(
        embeddings[0],
        embeddings[index]
    )

    print("\nSentence:", sentences[index])

    print("Similarity:", round(score, 4))
scores = calculate_similarity_scores(
    embeddings[0],
    embeddings
)

print("\nBatch similarity scores:", scores)
for index in range(1, len(sentences)):

    score = cosine_similarity(
        embeddings[0],
        embeddings[index]
    )

    print("\nSentence:", sentences[index])

    print("Similarity:", round(score, 4))
    scores = calculate_similarity_scores(
    embeddings[0],
    embeddings
)

print("\nBatch similarity scores:", scores)

individual_scores = [
    cosine_similarity(embeddings[0], vector)
    for vector in embeddings
]

assert np.allclose(
    scores,
    individual_scores,
    atol=1e-5
)

assert np.isclose(scores[0], 1.0, atol=1e-5)

print("Similarity validation passed.")