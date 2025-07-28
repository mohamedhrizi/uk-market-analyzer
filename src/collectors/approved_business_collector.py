import requests
import time
import random
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from config.settings import UK_TLD_PATTERNS, EXCLUDED_DOMAINS, EXCLUDED_KEYWORDS
from src.utils.logger import collector_logger
from src.utils.http_client import http_client

class ApprovedBusinessCollector:
    """
    Collecteur d'URLs depuis Approved Business (approvedbusiness.co.uk)
    Spécialisé dans les entreprises UK commerciales
    """
    
    def __init__(self):
        self.base_url = "https://www.approvedbusiness.co.uk"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-GB,en-US;q=0.9,en;q=0.8',
            'Connection': 'keep-alive',
        })
        collector_logger.info("ApprovedBusinessCollector initialized")
    
    def collect_from_approved_business(self, max_results=200):
        """
        Collecte URLs depuis Approved Business
        
        Args:
            max_results: Nombre maximum d'URLs à collecter
            
        Returns:
            Liste d'URLs commerciales collectées
        """
        
        all_urls = []
        categories = self._get_business_categories()
        results_per_category = max_results // len(categories)
        
        collector_logger.info(f"Starting Approved Business collection: {len(categories)} categories, max {max_results} results")
        
        for category in categories:
            collector_logger.info(f"Processing category: {category['name']}")
            
            try:
                category_urls = self._scrape_category(category, max_results=results_per_category)
                
                # Ajout métadonnées source
                for url_data in category_urls:
                    url_data['source'] = 'approved_business'
                    url_data['category'] = category['name']
                
                all_urls.extend(category_urls)
                collector_logger.info(f"Category '{category['name']}': {len(category_urls)} URLs collected")
                
                # Délai entre catégories
                time.sleep(random.uniform(2, 4))
                
            except Exception as e:
                collector_logger.error(f"Error collecting from category {category['name']}: {str(e)}")
                continue
        
        # Déduplication finale
        unique_urls = self._deduplicate_urls(all_urls)
        collector_logger.info(f"Approved Business collection completed: {len(unique_urls)} unique URLs")
        
        return unique_urls
    
    def _get_business_categories(self):
        """
        Retourne les catégories d'entreprises à scraper
        """
        return [
            {'name': 'software', 'url': '/companies/software'},
            {'name': 'business-services', 'url': '/companies/business-services'},
            {'name': 'marketing', 'url': '/companies/marketing'},
            {'name': 'consulting', 'url': '/companies/consulting'},
            {'name': 'technology', 'url': '/companies/technology'},
            {'name': 'retail', 'url': '/companies/retail'},
            {'name': 'finance', 'url': '/companies/finance'},
            {'name': 'legal', 'url': '/companies/legal'},
        ]
    
    def _scrape_category(self, category, max_results=50):
        """
        Scrape une catégorie spécifique
        
        Args:
            category: Dictionnaire avec name et url de la catégorie
            max_results: Nombre max de résultats pour cette catégorie
            
        Returns:
            Liste d'URLs pour cette catégorie
        """
        
        category_urls = []
        category_url = f"{self.base_url}{category['url']}"
        
        # Essayer différentes variations d'URL au cas où
        possible_urls = [
            category_url,
            f"{self.base_url}/search?category={category['name']}",
            f"{self.base_url}/directory/{category['name']}",
            f"{self.base_url}/businesses/{category['name']}",
        ]
        
        for url_attempt in possible_urls:
            try:
                collector_logger.info(f"Trying URL: {url_attempt}")
                
                response = self.session.get(url_attempt, timeout=15)
                
                if response.status_code == 200:
                    collector_logger.info(f"✅ Success accessing: {url_attempt}")
                    
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Chercher des liens d'entreprises avec différents sélecteurs
                    business_selectors = [
                        'a[href*="/company/"]',
                        'a[href*="/business/"]',
                        'a[href*="/profile/"]',
                        '.company-name a',
                        '.business-name a',
                        '.listing-title a',
                        'h2 a',
                        'h3 a',
                    ]
                    
                    for selector in business_selectors:
                        links = soup.select(selector)
                        
                        if links:
                            collector_logger.info(f"Found {len(links)} links with selector: {selector}")
                            
                            for link in links[:max_results]:
                                href = link.get('href', '')
                                title = link.get_text(strip=True)
                                
                                if href and title:
                                    # Construction URL complète
                                    if href.startswith('/'):
                                        full_url = urljoin(self.base_url, href)
                                    elif href.startswith('http'):
                                        full_url = href
                                    else:
                                        continue
                                    
                                    # Validation URL UK commerciale
                                    if self._is_valid_uk_business_url(full_url):
                                        domain = urlparse(full_url).netloc
                                        
                                        category_urls.append({
                                            'url': full_url,
                                            'title': title,
                                            'domain': domain,
                                            'snippet': f"Listed in {category['name']} on Approved Business"
                                        })
                                        
                                        if len(category_urls) >= max_results:
                                            break
                            
                            # Si on a trouvé des résultats avec ce sélecteur, pas besoin d'essayer les autres
                            if category_urls:
                                break
                    
                    # Si on a trouvé des résultats avec cette URL, pas besoin d'essayer les autres
                    if category_urls:
                        break
                        
                elif response.status_code == 404:
                    collector_logger.warning(f"404 Not Found: {url_attempt}")
                    continue
                else:
                    collector_logger.warning(f"Status {response.status_code}: {url_attempt}")
                    continue
                    
            except requests.exceptions.RequestException as e:
                collector_logger.warning(f"Request error for {url_attempt}: {str(e)}")
                continue
        
        return category_urls
    
    def _is_valid_uk_business_url(self, url):
        """
        Vérifie si l'URL est un site business UK valide
        """
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            
            # Exclusion du site Approved Business lui-même
            if 'approvedbusiness.co.uk' in domain:
                return False
            
            # Vérification TLD UK commercial
            is_uk_commercial = any(domain.endswith(tld) for tld in UK_TLD_PATTERNS)
            if not is_uk_commercial:
                return False
            
            # Exclusion domaines non-commerciaux
            is_excluded = any(excluded in domain for excluded in EXCLUDED_DOMAINS)
            if is_excluded:
                return False
            
            return True
            
        except:
            return False
    
    def _deduplicate_urls(self, urls):
        """
        Supprime les doublons par domaine
        """
        seen_domains = set()
        unique_urls = []
        
        for url_data in urls:
            domain = url_data['domain'].lower()
            if domain not in seen_domains:
                seen_domains.add(domain)
                unique_urls.append(url_data)
        
        return unique_urls
    
    def test_single_category(self, category_name='software', max_results=5):
        """
        Test d'une seule catégorie pour vérification
        
        Args:
            category_name: Nom de la catégorie à tester
            max_results: Nombre max de résultats test
            
        Returns:
            Liste des URLs collectées pour test
        """
        
        categories = self._get_business_categories()
        category = next((cat for cat in categories if cat['name'] == category_name), None)
        
        if not category:
            collector_logger.error(f"Category {category_name} not found")
            return []
        
        collector_logger.info(f"Testing Approved Business category: {category_name}")
        
        try:
            urls = self._scrape_category(category, max_results)
            
            collector_logger.info(f"Test {category_name}: {len(urls)} URLs collected")
            
            # Affichage échantillon pour debug
            for i, url_data in enumerate(urls, 1):
                collector_logger.info(f"  {i}. {url_data['domain']} - {url_data['title'][:50]}")
            
            return urls
            
        except Exception as e:
            collector_logger.error(f"Test {category_name} failed: {str(e)}")
            return []