from data_deduplicator import remove_duplicates
from data_processor import load_json


documents = load_json(
    "cleaned_knowledge_base.json"
)

# Create a separate test collection
test_documents = documents.copy()

# Introduce an exact duplicate
test_documents.append(documents[0].copy())

# Introduce a URL-based duplicate
duplicate = documents[0].copy()

duplicate["link"] = (
    duplicate["link"].split("#")[0] + "#introduction"
)

test_documents.append(duplicate)

# Execute deduplication
unique_documents = remove_duplicates(test_documents)

# Verify the result
original_ids = remove_duplicates(documents)

assert len(unique_documents) == len(original_ids)

assert len(set(d["id"] for d in unique_documents)) == len(unique_documents)

print("Duplicate detection test passed.")