import requests
import os
from dotenv import load_dotenv

load_dotenv()

def search_repositories(query: str, limit: int = 5) -> dict:
    """
    Searches GitHub repositories using the public API.
    Returns structured JSON with repository details.
    """
    url = "https://api.github.com/search/repositories"
    headers = {
        "Accept": "application/vnd.github.v3+json"
    }
    
    # Optional: Use token if available to avoid rate limits
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"token {token}"
        
    params = {
        "q": query,
        "sort": "stars",
        "order": "desc",
        "per_page": limit
    }
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        results = []
        for item in data.get("items", []):
            results.append({
                "name": item.get("name"),
                "description": item.get("description"),
                "stars": item.get("stargazers_count"),
                "url": item.get("html_url")
            })
            
        return {"repositories": results}
        
    except requests.exceptions.RequestException as e:
        return {"error": f"GitHub API request failed: {str(e)}"}
