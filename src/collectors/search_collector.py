import requests
import time
from urllib.parse import urlparse
from config.api_keys import APIKeys
from config.settings import UK_TLD_PATTERNS
from src.utils.logger import collector_logger

class GoogleSearchCollector:
    def __init__(self):
        APIKeys.validate_required_keys()
        self.api_key = APIKeys.GOOGLE_API_KEY
        self.search_engine_id = APIKeys.GOOGLE_SEARCH_ENGINE_ID
        self.base_url = "https://www.googleapis.com/customsearch/v1"
        collector_logger.info("GoogleSearchCollector initialized")


    def collect_urls(self, queries, max_results=1000):
        all_urls = []
        collector_logger.info(f"Starting Google Search collection: {len(queries)} queries, max {max_results} results")

        for query in queries:
            collector_logger.info(f"Processing query: '{query}'")

            # Fix: Au moins 1 page par requête, même avec limite faible
            results_per_query = max(max_results // len(queries), 10)  # Minimum 10 par requête
            num_pages = min(results_per_query // 10, 10)  # Au moins 1 page
            num_pages = max(num_pages, 1)  # Force au moins 1 page

            collector_logger.info(f"Will fetch {num_pages} pages for query '{query}'")

            query_urls = []
            for page in range(num_pages):
                start_index = page * 10 + 1

                try:
                    params = {
                        'key': self.api_key,
                        'cx': self.search_engine_id,
                        'q': query,
                        'start': start_index,
                        'num': 10
                    }

                    collector_logger.info(f"API call for '{query}', page {page+1}, start={start_index}")

                    response = requests.get(self.base_url, params=params, timeout=10)
                    response.raise_for_status()

                    data = response.json()
                    collector_logger.info(f"API response keys: {list(data.keys())}")

                    # Debug: voir ce qu'on reçoit
                    if 'items' in data:
                        collector_logger.info(f"Found {len(data['items'])} items for query '{query}', page {page+1}")

                        for item in data['items']:
                            url = item.get('link', '')
                            collector_logger.info(f"Checking URL: {url}")

                            if self._is_valid_uk_url(url):
                                url_data = {
                                    'url': url,
                                    'title': item.get('title', ''),
                                    'domain': urlparse(url).netloc,
                                    'source': 'google_search',
                                    'query': query
                                }
                                query_urls.append(url_data)
                                collector_logger.info(f"Added valid UK URL: {url}")
                            else:
                                collector_logger.info(f"Rejected non-UK URL: {url}")
                    else:
                        collector_logger.warning(f"No 'items' in response for query '{query}', page {page+1}")
                        if 'searchInformation' in data:
                            total_results = data['searchInformation'].get('totalResults', '0')
                            collector_logger.info(f"Total results available: {total_results}")

                    time.sleep(0.1)

                except Exception as e:
                    collector_logger.error(f"Error page {page+1} for '{query}': {str(e)}")
                    continue

            collector_logger.info(f"Query '{query}': {len(query_urls)} URLs collected")
            all_urls.extend(query_urls)
            time.sleep(1)

        # Déduplication par domaine
        unique_urls = self._deduplicate_by_domain(all_urls)

        collector_logger.info(f"Collection completed: {len(unique_urls)} unique URLs from {len(all_urls)} total")

        return unique_urls

    def _is_valid_uk_url(self, url):
        """Vérifie si l'URL est un site UK valide"""
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            
            # Debug: afficher le domaine testé
            collector_logger.info(f"Testing domain: {domain}")
            
            # Test chaque pattern UK
            for tld in UK_TLD_PATTERNS:
                if domain.endswith(tld):
                    collector_logger.info(f"Domain {domain} matches pattern {tld}")
                    return True
            
            collector_logger.info(f"Domain {domain} does not match any UK pattern")
            return False
            
        except Exception as e:
            collector_logger.error(f"Error validating URL {url}: {e}")
            return False

    def _deduplicate_by_domain(self, urls):
        """Supprime les doublons par domaine racine"""
        seen_domains = set()
        unique_urls = []
        
        for url_data in urls:
            domain = url_data['domain'].lower()
            if domain not in seen_domains:
                seen_domains.add(domain)
                unique_urls.append(url_data)
                
        return unique_urls