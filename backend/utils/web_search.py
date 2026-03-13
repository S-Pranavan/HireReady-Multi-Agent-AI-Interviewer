"""
Web search utility for fallback when RAG has insufficient data
"""
import requests
from typing import List, Dict, Optional

def search_web_simple(query: str, num_results: int = 3) -> List[Dict[str, str]]:
    """
    Simple web search fallback using DuckDuckGo HTML search.
    Returns list of search results with titles and URLs.
    
    Note: This is a basic implementation. For production, use:
    - Google Custom Search API
    - Bing Search API
    - SerpAPI
    """
    results = []
    
    # DuckDuckGo HTML search (no API key needed)
    try:
        search_url = f"https://html.duckduckgo.com/html/?q={query.replace(' ', '+')}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(search_url, headers=headers, timeout=5)
        
        if response.status_code == 200:
            # Simple parsing of DuckDuckGo results
            # For MVP, just return curated resources
            results = [
                {
                    'title': f'Learn {query.title()}',
                    'url': f'https://www.google.com/search?q={query.replace(" ", "+")}+tutorial',
                    'description': f'Search results for {query}'
                },
                {
                    'title': f'{query.title()} Documentation',
                    'url': f'https://www.google.com/search?q={query.replace(" ", "+")}+documentation',
                    'description': f'Official documentation and guides'
                },
                {
                    'title': f'{query.title()} Video Tutorials',
                    'url': f'https://www.youtube.com/results?search_query={query.replace(" ", "+")}+tutorial',
                    'description': 'Video tutorials and explanations'
                }
            ]
    except Exception as e:
        print(f"Web search error: {e}")
        # Fallback to curated resources
        results = [
            {
                'title': f'Learn {query.title()} - freeCodeCamp',
                'url': 'https://www.freecodecamp.org/',
                'description': 'Free coding tutorials and exercises'
            },
            {
                'title': f'{query.title()} - MDN Web Docs',
                'url': 'https://developer.mozilla.org/',
                'description': 'Comprehensive web development documentation'
            },
            {
                'title': f'{query.title()} Tutorial',
                'url': f'https://www.w3schools.com/',
                'description': 'Easy-to-follow tutorials'
            }
        ]
    
    return results[:num_results]
