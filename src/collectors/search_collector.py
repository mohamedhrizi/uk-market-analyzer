import requests
import time
from urllib.parse import urlparse
from config.api_keys import APIKeys
from config.settings import UK_COMMERCIAL_TLD_PATTERNS, EXCLUDED_DOMAINS, EXCLUDED_KEYWORDS
from src.utils.logger import collector_logger
from src.collectors.sme_targeting import generate_sme_queries, CORPORATE_PATTERNS

class GoogleSearchCollector:
    """Collector for UK SME URLs using Google Custom Search API"""
    
    def __init__(self):
        APIKeys.validate_required_keys()
        self.api_key = APIKeys.GOOGLE_API_KEY
        self.search_engine_id = APIKeys.GOOGLE_SEARCH_ENGINE_ID
        self.base_url = "https://www.googleapis.com/customsearch/v1"
        collector_logger.info("GoogleSearchCollector initialized - Commercial focus")
    
    def collect_urls(self, queries, max_results=1000):
        """Collect URLs with commercial filtering"""
        all_urls = []
        results_per_query = max_results // len(queries)
        
        collector_logger.info(f"Starting commercial URL collection: {len(queries)} queries, max {max_results} results")
        
        for query in queries:
            collector_logger.info(f"Processing query: '{query}'")
            query_urls = []
            
            try:
                params = {
                    'key': self.api_key,
                    'cx': self.search_engine_id,
                    'q': query,
                    'num': min(results_per_query, 10),  # Max 10 per request
                    'gl': 'uk',
                    'hl': 'en'
                }
                
                response = requests.get(self.base_url, params=params, timeout=15)
                response.raise_for_status()
                data = response.json()
                
                if 'error' in data:
                    collector_logger.error(f"Google API error: {data['error'].get('message', 'Unknown error')}")
                    continue
                    
                if 'items' in data:
                    for item in data['items']:
                        url = item.get('link', '')
                        domain = urlparse(url).netloc.lower()
                        
                        # Basic UK commercial filtering
                        if any(tld in domain for tld in ['.co.uk', '.com', '.org.uk']):
                            if not any(excluded in domain for excluded in EXCLUDED_DOMAINS):
                                query_urls.append({
                                    'url': url,
                                    'domain': domain,
                                    'title': item.get('title', ''),
                                    'source': 'google_search'
                                })
                
                collector_logger.info(f"Found {len(query_urls)} potential commercial URLs")
                all_urls.extend(query_urls)
                time.sleep(2)  # Rate limiting
                
            except Exception as e:
                collector_logger.error(f"Error processing query '{query}': {str(e)}")
                time.sleep(5)  # Longer delay on error
                continue
            
            query_urls = []
        # Remove duplicates
        seen = set()
        unique_urls = []
        for url_data in all_urls:
            if url_data['domain'] not in seen:
                seen.add(url_data['domain'])
                unique_urls.append(url_data)
        
        collector_logger.info(f"Total unique URLs collected: {len(unique_urls)}")
        return unique_urls
    
    def _is_valid_commercial_url(self, url, title='', snippet=''):
        """
        Verifies if the URL is a valid UK SME website
        
        Args:
            url: URL to verify
            title: Page title
            snippet: Page description
            
        Returns:
            True if valid SME site
        """
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            
            # 1. Vérification TLD commercial UK
            is_uk_commercial = any(domain.endswith(tld) for tld in UK_COMMERCIAL_TLD_PATTERNS)
            if not is_uk_commercial:
                return False
            
            # 2. Exclusion domaines gouvernementaux/éducatifs
            is_excluded_domain = any(excluded in domain for excluded in EXCLUDED_DOMAINS)
            if is_excluded_domain:
                collector_logger.debug(f"[EXCLUDED_DOMAIN] {domain}")
                return False
            
            # 3. Exclusion of corporate/enterprise domains
            text_to_check = f"{title} {snippet} {url}".lower()
            has_excluded_keywords = any(keyword in text_to_check for keyword in EXCLUDED_KEYWORDS)
            is_corporate = any(pattern in text_to_check for pattern in CORPORATE_PATTERNS)
            if has_excluded_keywords or is_corporate:
                collector_logger.debug(f"[EXCLUDED_KEYWORDS/CORPORATE] {domain} - {title}")
                return False
            
            # 4. Validation basique de l'URL
            if not parsed.scheme or parsed.scheme not in ['http', 'https']:
                return False
            
            collector_logger.debug(f"[VALID_COMMERCIAL] {domain}")
            return True
            
        except Exception as e:
            collector_logger.error(f"Error validating URL {url}: {str(e)}")
            return False
    
    def _deduplicate_by_domain(self, urls):
        """
        Supprime les doublons par domaine racine
        Garde le premier URL trouvé par domaine
        """
        seen_domains = set()
        unique_urls = []
        duplicates_count = 0
        
        for url_data in urls:
            domain = url_data['domain'].lower()
            
            if domain not in seen_domains:
                seen_domains.add(domain)
                unique_urls.append(url_data)
            else:
                duplicates_count += 1
        
        collector_logger.info(f"Deduplication: {duplicates_count} duplicates removed")
        return unique_urls
    
    def get_commercial_search_queries(self):
        """Returns SME-optimized search queries"""
        return generate_sme_queries()