
import requests
import time

from bs4 import BeautifulSoup
from urllib.parse import urlparse


def extract_web_content(url, max_paragraphs=3, max_words=120):

    try:

        # Restrict extraction to Hugging Face blogs
        parsed = urlparse(url)

        if (
            parsed.scheme != "https"
            or parsed.netloc.lower() != "huggingface.co"
            or not parsed.path.startswith("/blog/")
        ):
            return ""

        # Introduce a delay between requests
        time.sleep(2)

        # Retrieve webpage
        response = requests.get(
            url,
            timeout=15,
            allow_redirects=False
        )

        response.raise_for_status()

        if response.status_code != 200:
            return ""

        # Parse HTML
        soup = BeautifulSoup(
            response.content,
            "html.parser"
        )

        # Locate article content
        container = soup.select_one(".blog-content")

        if container is None:
            print("Article container not found.")
            return ""

        # Extract paragraphs
        paragraphs = container.find_all("p")

        extracted_text = []

        for paragraph in paragraphs:

            text = paragraph.get_text(
                separator=" ",
                strip=True
            )

            text = " ".join(text.split())

            # Skip short or empty paragraphs
            if len(text) < 60:
                continue

            # Skip selected unrelated content
            if text.lower().startswith((
                "figure ",
                "table ",
                "we will take appropriate actions"
            )):
                continue

            extracted_text.append(text)

            # Stop after enough paragraphs
            if len(extracted_text) >= max_paragraphs:
                break

        # Combine selected paragraphs
        content = " ".join(extracted_text)

        # Limit extracted text length
        words = content.split()

        content = " ".join(words[:max_words])

        return content

    except requests.exceptions.Timeout:
        print("Web extraction timed out.")
        return ""

    except requests.exceptions.RequestException as error:
        print("Web extraction failed:", error)
        return ""

    except ValueError:
        print("Invalid article URL.")
        return ""


# Independent testing
if __name__ == "__main__":

    url = "https://huggingface.co/blog/qvac/visionpsy2-blog"

    content = extract_web_content(url)

    print("Extracted content:")
    print(content)

    print("\nCharacters:", len(content))
    print("Words:", len(content.split()))
