
import feedparser
import json
import requests
from date_utils import normalize_date
from ingestion.web_extractor import extract_web_content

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
    articles = []

    for article in feed.entries[:5]:

        published_date = article.get("published", "")

        link = article.get("link", "")

        summary = article.get("summary", "") or ""

        summary_origin = (
            "rss_summary" if summary.strip() else "missing"
        )

        # Fallback extraction for Hugging Face
        if not summary.strip() and source_name == "Hugging Face":

            print("RSS summary missing. Using web extraction...")

            summary = extract_web_content(link)

            summary_origin = (
                "web_excerpt" if summary else "missing"
            )

        article_data = {
            "source": source_name,
            "title": article.get("title", ""),
            "link": link,
            "published": published_date,
            "published_utc": normalize_date(published_date),
            "summary": summary,
            "summary_origin": summary_origin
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
