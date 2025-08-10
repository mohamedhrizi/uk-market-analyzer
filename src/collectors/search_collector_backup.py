import requests
import time
from urllib.parse import urlparse
from config.api_keys import APIKeys
from config.settings import UK_COMMERCIAL_TLD_PATTERNS, EXCLUDED_DOMAINS, EXCLUDED_KEYWORDS
from src.utils.logger import collector_logger

class GoogleSearchCollector:
    """Collecteur d'URLs via Google Custom Search API - Focus commercial"""
    
    def __init__(self):
        # Validation clés API
        APIKeys.validate_required_keys()
        
        self.api_key = APIKeys.GOOGLE_API_KEY
        self.search_engine_id = APIKeys.GOOGLE_SEARCH_ENGINE_ID
        self.base_url = "https://www.googleapis.com/customsearch/v1"
        
        collector_logger.info("GoogleSearchCollector initialized - Commercial focus")
    
    def collect_urls(self, queries, max_results=1000):
        """
        Collecte URLs depuis Google Search avec filtrage commercial
        
        Args:
            queries: Liste de requêtes de recherche
            max_results: Nombre maximum de résultats
        
        Returns:
            Liste d'URLs commerciales uniques
        """
        
        all_urls = []
        results_per_query = max_results // len(queries)
        
        collector_logger.info(f"Starting commercial URL collection: {len(queries)} queries, max {max_results} results")
        
        for query in queries:
            collector_logger.info(f"Processing query: '{query}'")
            
            # Calcul nombre de pages (10 résultats par page max)
            num_pages = min(results_per_query // 10, 10)  # API limite à 100 résultats
            
            query_urls = []
            for page in range(num_pages):
                start_index = page * 10 + 1
                
                try:
                    # Appel API Google
                    params = {
                        'key': self.api_key,
                        'cx': self.search_engine_id,
                        'q': query,
                        'start': start_index,
                        'num': 10,
                        'gl': 'uk',  # Résultats UK prioritaires
                        'hl': 'en',  # Interface en anglais
                    }
                    
                    response = requests.get(self.base_url, params=params, timeout=10)
                    response.raise_for_status()
                    
                    data = response.json()
                    
                    # Extraction des URLs avec filtrage commercial
                    if 'items' in data:
                        for item in data['items']:
                            url = item.get('link', '')
                            title = item.get('title', '')
                            snippet = item.get('snippet', '')
                            
                            if self._is_valid_commercial_url(url, title, snippet):
                                query_urls.append({
                                    'url': url,
                                    'title': title,
                                    'snippet': snippet,
                                    'domain': urlparse(url).netloc,
                                    'source': 'google_search',
                                    'query': query
                                })
                    
                    # Délai entre pages pour respecter rate limit
                    time.sleep(0.1)
                    
                except Exception as e:
                    collector_logger.error(f"Error page {page+1} for '{query}': {str(e)}")
                    continue
            
            collector_logger.info(f"Query '{query}': {len(query_urls)} commercial URLs collected")
            all_urls.extend(query_urls)
            
            # Délai entre requêtes
            time.sleep(1)
        
        # Déduplication par domaine
        unique_urls = self._deduplicate_by_domain(all_urls)
        
        collector_logger.info(f"Collection completed: {len(unique_urls)} unique commercial URLs from {len(all_urls)} total")
        
        return unique_urls
    
    def _is_valid_commercial_url(self, url, title='', snippet=''):
        """
        Vérifie si l'URL est un site commercial UK valide
        
        Args:
            url: URL à vérifier
            title: Titre de la page
            snippet: Description de la page
            
        Returns:
            True si site commercial valide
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
            
            # 3. Exclusion basée sur mots-clés dans titre/snippet
            text_to_check = f"{title} {snippet} {url}".lower()
            has_excluded_keywords = any(keyword in text_to_check for keyword in EXCLUDED_KEYWORDS)
            if has_excluded_keywords:
                collector_logger.debug(f"[EXCLUDED_KEYWORDS] {domain} - {title}")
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
        """
        Retourne des requêtes optimisées pour sites commerciaux UK
        """
        return [
            # Requêtes générales business
            "site:.co.uk business",
            "site:.co.uk company",
            "site:.co.uk services",
            "site:.co.uk shop",
            "site:.co.uk store",
            
            # Secteurs spécifiques
            "site:.co.uk restaurant",
            "site:.co.uk hotel",
            "site:.co.uk retail",
            "site:.co.uk consulting",
            "site:.co.uk marketing",
            "site:.co.uk technology",
            "site:.co.uk finance",
            "site:.co.uk legal",
            "site:.co.uk property",
            "site:.co.uk healthcare private",
            
            # Pages contact/about
            "inurl:.co.uk contact",
            "inurl:.co.uk about",
            "inurl:.co.uk careers",
            
            # Organisations commerciales
            "site:.org.uk business",
            "site:.ltd.uk",
            "site:.plc.uk",
        ]