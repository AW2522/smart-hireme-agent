import requests
import re
from src.config import settings

def clean_html(text: str) -> str:
    if not text:
        return ""
    # Strip HTML tags
    clean = re.compile('<.*?>')
    return re.sub(clean, '', text)

def search_jobs(query: str, location: str, count: int) -> list:
    """
    Searches jobs via the Adzuna API using query, location, and count.
    Returns a list of job dicts.
    """
    country = settings.ADZUNA_COUNTRY
    url = f"https://api.adzuna.com/v1/api/jobs/{country}/search/1"

    params = {
        "app_id": settings.ADZUNA_APP_ID,
        "app_key": settings.ADZUNA_APP_KEY,
        "results_per_page": count,
        "what": query,
        "where": location
    }

    try:
        response = requests.get(url, params=params, timeout=15)
        if response.status_code != 200:
            print(f"Warning: Adzuna API returned status code {response.status_code}")
            return []

        data = response.json()
        results = data.get("results", [])

        job_listings = []
        for job in results:
            min_sal = job.get("salary_min")
            max_sal = job.get("salary_max")

            if min_sal is not None and max_sal is not None:
                salary_str = f"{min_sal} - {max_sal}"
            elif min_sal is not None:
                salary_str = f"From {min_sal}"
            elif max_sal is not None:
                salary_str = f"Up to {max_sal}"
            else:
                salary_str = "Not specified"

            desc = clean_html(job.get("description", ""))
            if len(desc) > 600:
                desc = desc[:597] + "..."

            company_name = job.get("company", {}).get("display_name", "Not specified")
            loc_name = job.get("location", {}).get("display_name", "Not specified")

            job_listings.append({
                "id": str(job.get("id", "")),
                "title": clean_html(job.get("title", "")),
                "company": company_name,
                "location": loc_name,
                "salary_range": salary_str,
                "description": desc,
                "url": job.get("redirect_url", "")
            })

        print(f"Found {len(job_listings)} jobs")
        return job_listings

    except Exception as e:
        print(f"Warning: Failed to fetch jobs from Adzuna API: {e}")
        return []
