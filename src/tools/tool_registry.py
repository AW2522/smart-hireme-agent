import json
from src.tools.job_search import search_jobs
from src.tools.job_scraper import scrape_job_details

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "search_jobs",
            "description": "Searches for job listings on the Adzuna API using query, location, and result count limit.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search term or job role title (e.g. 'Software Engineer')."
                    },
                    "location": {
                        "type": "string",
                        "description": "City or region to search in (e.g. 'London')."
                    },
                    "count": {
                        "type": "integer",
                        "description": "Number of job listings to retrieve."
                    }
                },
                "required": ["query", "location", "count"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "scrape_job_details",
            "description": "Scrapes and cleans full job description text from a job listing URL.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "The job page URL to extract text from."
                    }
                },
                "required": ["url"]
            }
        }
    }
]

def execute_tool(name: str, args: dict) -> str:
    """
    Executes the named tool with provided arguments dictionary and returns the result as a string.
    """
    print(f"Tool Executed: {name}")
    try:
        if name == "search_jobs":
            query = args["query"]
            location = args["location"]
            count = int(args["count"])
            results = search_jobs(query, location, count)
            return json.dumps(results)

        elif name in ("scrape_job_details", "fetch_job_details"):
            url = args["url"]
            results = scrape_job_details(url)
            return results

        else:
            return f"Error: Tool '{name}' not recognized."
    except Exception as e:
        return f"Error executing tool '{name}': {str(e)}"
