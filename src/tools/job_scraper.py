import requests
import re

def scrape_job_details(url: str) -> str:
    """
    Fetches job details from the given URL using a realistic User-Agent,
    strips HTML tags, collapses whitespace, and returns first 1500 characters.
    """
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/115.0.0.0 Safari/537.36"
        )
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            print(f"Warning: Scraper got status code {response.status_code} for {url}")
            return "The details could not be fetched."

        html = response.text
        # Strip all HTML tags
        text = re.sub(r"<[^>]*>", " ", html)
        # Collapse whitespace
        text = re.sub(r"\s+", " ", text).strip()

        print(f"Scraped URL: {url}")
        return text[:1500]

    except Exception as e:
        print(f"Warning: Failed to scrape URL '{url}': {e}")
        return "The details could not be fetched."
