"""
Google Search Collector for UK Market Analyzer
"""

import time
from typing import List, Dict
from urllib.parse import urlparse
from ..utils.logger import collector_logger
from ..utils.http_client import http_client
from config.api_keys import APIKeys
from config.settings import (
    GOOGLE_API_CONFIG,
    UK_SEARCH_QUERIES,
    UK_COMMERCIAL_TLD_PATTERNS,
    EXCLUDED_DOMAINS
)
from .search_collector import SearchCollector

class GoogleSearchCollector(SearchCollector):
    """
    Specialized collector using Google Custom Search API
    """
    
    def __init__(self):
        super().__init__()
        self.search_engine_id = APIKeys.GOOGLE_SEARCH_ENGINE_ID
        self.api_key = APIKeys.GOOGLE_API_KEY
        
        if not self.api_key or not self.search_engine_id:
            raise ValueError("Google API configuration missing. Check your API keys.")
            
        collector_logger.info("GoogleSearchCollector initialized")
    
    def collect_urls(self, queries: List[str] = None, max_results: int = 100) -> List[Dict]:
        """
        Collect URLs using Google Custom Search API
        
        Args:
            queries: Custom search queries (optional)
            max_results: Maximum number of URLs to collect
            
        Returns:
            List of dictionaries containing URL information
        """
        if not queries:
            queries = UK_SEARCH_QUERIES
            
        collector_logger.info(f"Starting Google URL collection - {len(queries)} queries")
        
        all_urls = []
        urls_per_query = max(1, max_results // len(queries))
        
        for query in queries:
            try:
                # Calculate pagination
                num_pages = min(
                    (urls_per_query + GOOGLE_API_CONFIG['result_count'] - 1) // GOOGLE_API_CONFIG['result_count'],
                    GOOGLE_API_CONFIG['max_pages']
                )
                
                for page in range(num_pages):
                    start_index = page * GOOGLE_API_CONFIG['result_count'] + 1
                    
                    params = {
                        'key': self.api_key,
                        'cx': self.search_engine_id,
                        'q': query,
                        'start': start_index,
                        'num': GOOGLE_API_CONFIG['result_count']
                    }
                    
                    response = http_client.get(GOOGLE_API_CONFIG['base_url'], params=params)
                    response.raise_for_status()
                    data = response.json()
                    
                    if 'items' not in data:
                        collector_logger.warning(f"No results for query: {query} (page {page + 1})")
                        break
                    
                    # Process results
                    for item in data['items']:
                        url = item.get('link', '')
                        if not url:
                            continue
                            
                        domain = urlparse(url).netloc.lower()
                        
                        # Apply filters
                        if any(pattern in domain for pattern in UK_COMMERCIAL_TLD_PATTERNS):
                            if domain not in EXCLUDED_DOMAINS:
                                url_data = {
                                    'url': url,
                                    'domain': domain,
                                    'title': item.get('title', ''),
                                    'description': item.get('snippet', ''),
                                    'source': 'google',
                                    'query': query
                                }
                                all_urls.append(url_data)
                    
                    # Check if we have enough URLs
                    if len(all_urls) >= max_results:
                        collector_logger.info(f"Reached target of {max_results} URLs")
                        break
                        
                    # Delay between pages
                    if page < num_pages - 1:
                        time.sleep(2)  # Respect Google API rate limits
                        
            except Exception as e:
                collector_logger.error(f"Error collecting URLs for query '{query}': {str(e)}")
                continue
            
            if len(all_urls) >= max_results:
                break
        
        collector_logger.info(f"Google collection complete: {len(all_urls)} URLs collected")
        return all_urls[:max_results]
