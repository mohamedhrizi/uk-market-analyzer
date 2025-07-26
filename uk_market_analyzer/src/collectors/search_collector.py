
import requests
import time
from urllib.parse import urlparse
from config.api_keys import APIKeys
from config.settings import UK_TLD_PATTERNS
from src.utils.logger import collector_logger
from src.utils.http_client import http_client

class GoogleSearchCollector:
    def __init__(self):
        APIKeys.validate_required_keys()
        self.api_key = APIKeys.GOOGLE_API_KEY
        self.search_engine_id = APIKeys.GOOGLE_SEARCH_ENGINE_ID
        self.base_url = "https://www.googleapis.com/customsearch/v1"
        collector_logger.info("🚀 Initialisation GoogleSearchCollector")

    def collect_urls(self, queries, max_results=10000):
        all_urls = []
        results_per_query = max_results // len(queries)

        for query in queries:
            num_pages = min(results_per_query // 10, 10)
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
                    response = requests.get(self.base_url, params=params, timeout=10)
                    response.raise_for_status()
                    data = response.json()
                    if 'items' in data:
                        for item in data['items']:
                            url = item.get('link', '')
                            if self._is_valid_uk_url(url):
                                query_urls.append({
                                    'url': url,
                                    'title': item.get('title', ''),
                                    'domain': urlparse(url).netloc,
                                    'source': 'google_search',
                                    'query': query
                                })
                    time.sleep(0.1)
                except Exception as e:
                    collector_logger.error(f"❌ Erreur page {page+1} pour '{query}': {str(e)}")
            all_urls.extend(query_urls)
            time.sleep(1)

        unique_urls = self._deduplicate_by_domain(all_urls)
        return unique_urls

    def _is_valid_uk_url(self, url):
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            return any(domain.endswith(tld) for tld in UK_TLD_PATTERNS)
        except:
            return False

    def _deduplicate_by_domain(self, urls):
        seen_domains = set()
        unique_urls = []
        for url_data in urls:
            domain = url_data['domain'].lower()
            if domain not in seen_domains:
                seen_domains.add(domain)
                unique_urls.append(url_data)
        return unique_urls
