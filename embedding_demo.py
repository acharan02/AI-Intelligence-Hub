
import math


sentences = [
    "AI helps doctors diagnose diseases",
    "Machine learning helps physicians detect illnesses",
    "Football players practice every day"
]


# Manually defined demonstration vectors
vectors = [
    [0.90, 0.80, 0.10],
    [0.85, 0.75, 0.15],
    [0.10, 0.20, 0.95]
]


# Inspect vector representations
for sentence, vector in zip(sentences, vectors):

    print("Sentence:", sentence)

    print("Vector:", vector)

    print("Dimensions:", len(vector))

    print("-" * 50)


# Calculate distances
distance_ab = math.dist(
    vectors[0],
    vectors[1]
)

distance_ac = math.dist(
    vectors[0],
    vectors[2]
)


print("Distance between A and B:", round(distance_ab, 4))

print("Distance between A and C:", round(distance_ac, 4))


if distance_ab < distance_ac:

    print("Sentence A is closer to Sentence B.")
