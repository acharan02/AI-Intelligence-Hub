
import feedparser
import json
import requests

# Define news sources
sources = {
    "OpenAI": "https://openai.com/news/rss.xml",
    "Google AI": "https://blog.google/innovation-and-ai/technology/ai/rss/",
    "Hugging Face": "https://huggingface.co/blog/feed.xml",

}


# Reusable news collection function

def collect_news(source_name, url):

    print(f"\nSource: {source_name}")

    # Download RSS feed
    try:
        response = requests.get(url, timeout=15)

        response.raise_for_status()

        feed = feedparser.parse(response.content)

    # Handle timeout errors
    except requests.exceptions.Timeout:
        print("Error: Request timed out.")
        return []

    # Handle other HTTP and connection errors
    except requests.exceptions.RequestException as error:
        print("Request failed:", error)
        return []

    # Check for parsing issues
    if feed.bozo:
        print("Warning: RSS parsing issue detected.")
        print(feed.get("bozo_exception", "Unknown parsing issue"))

    # Check whether articles are available
    if not feed.entries:
        print("Warning: No articles found.")
        return []

    print("HTTP Status:", response.status_code)
    print("Total articles available:", len(feed.entries))

    articles = []

    # Extract article information
    for article in feed.entries[:5]:

        article_data = {
            "source": source_name,
            "title": article.get("title", ""),
            "link": article.get("link", ""),
            "published": article.get("published", ""),
            "summary": article.get("summary", "")
        }

        articles.append(article_data)

    return articles



# Combine articles from all sources

all_articles = []
failed_sources = []

for source_name, url in sources.items():

    collected_articles = collect_news(source_name, url)

    if not collected_articles:
        failed_sources.append(source_name)

    all_articles.extend(collected_articles)


print("\nTotal collected articles:", len(all_articles))

if failed_sources:

    print("Failed sources:", failed_sources)
    print("Existing JSON file was not changed.")

elif all_articles:

    with open("articles.json", "w", encoding="utf-8") as file:
        json.dump(all_articles, file, indent=4, ensure_ascii=False)

    print("All articles saved successfully.")

else:
    print("No articles collected.")
