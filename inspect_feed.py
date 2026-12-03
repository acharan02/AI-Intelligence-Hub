import requests
import feedparser

url = "https://huggingface.co/blog/feed.xml"

response = requests.get(url, timeout=15)
response.raise_for_status()

feed = feedparser.parse(response.content)

if feed.entries:

    article = feed.entries[0]

    print("Available fields:")
    print(list(article.keys()))

    print("\nTitle:")
    print(article.get("title", ""))

    print("\nSummary:")
    print(repr(article.get("summary", "")))

    print("\nDescription:")
    print(repr(article.get("description", "")))

    print("\nContent:")
    print(article.get("content", []))

    print("\nLink:")
    print(article.get("link", ""))

else:
    print("No articles found.")