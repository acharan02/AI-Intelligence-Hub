import json

# Read stored JSON data
with open("articles.json", "r", encoding="utf-8") as file:
    articles = json.load(file)

# Verify the loaded data
print("Data type:", type(articles))
print("Total articles loaded:", len(articles))

# Display the stored articles
for index, article in enumerate(articles, start=1):

    print(f"\nArticle {index}")
    print("Source:", article["source"])
    print("Title:", article["title"])
    print("Published:", article["published"])

    print("-" * 80)
