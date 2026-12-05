
import requests
import feedparser
import json
from date_utils import normalize_date

# arXiv API endpoint
url = "https://export.arxiv.org/api/query"

# Search parameters
params = {
    "search_query": "cat:cs.AI OR cat:cs.LG OR cat:cs.CL",
    "start": 0,
    "max_results": 10,
    "sortBy": "submittedDate",
    "sortOrder": "descending"
}


# Research collection function
def collect_research():

    print("Collecting research papers from arXiv...")

    try:
        response = requests.get(
            url,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        print("HTTP Status:", response.status_code)

        feed = feedparser.parse(response.content)

    except requests.exceptions.Timeout:
        print("Error: arXiv request timed out.")
        return []

    except requests.exceptions.RequestException as error:
        print("Request failed:", error)
        return []

    # Check for parsing issues
    if feed.bozo:
        print("Warning: Feed parsing issue detected.")
        print(feed.get("bozo_exception", ""))

    # Check whether research papers are available
    if not feed.entries:
        print("No research papers found.")
        return []

    print("Research papers retrieved:", len(feed.entries))

    papers = []

    # Extract research paper information
    for entry in feed.entries:

        link = entry.get("link", "")
        title = " ".join(entry.get("title", "").split())
        summary = " ".join(entry.get("summary", "").split())
        published_date = entry.get("published", "")
        updated_date = entry.get("updated", "")
        
        # Validate research paper link
        if not link.startswith((
            "https://arxiv.org/abs/",
            "http://arxiv.org/abs/"
        )):
            print("Invalid research paper link detected.")
            return []

        # Validate essential fields
        if not title or not summary:
            print("Research paper contains missing information.")
            return []

        
        paper_data = {
            "source": "arXiv",
            "type": "research",
            "title": title,
            "link": link,
            "published": published_date,
            "published_utc": normalize_date(published_date),
            "updated": updated_date,
            "updated_utc": normalize_date(updated_date),
            "summary": summary,
            "authors": [
                author.get("name", "")
                for author in entry.get("authors", [])
            ],
            "categories": [
                tag.get("term", "")
                for tag in entry.get("tags", [])
            ]
        }


        papers.append(paper_data)

    return papers


# Research storage function
def save_research(papers):

    if not papers:
        print("No papers saved. Existing file was not changed.")
        return

    with open(
        "research_papers.json", "w", encoding="utf-8"
    ) as file:

        json.dump(
            papers,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("Research papers saved successfully.")


# Main execution block
if __name__ == "__main__":

    papers = collect_research()

    print("Total papers collected:", len(papers))

    save_research(papers)
