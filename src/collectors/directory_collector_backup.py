import requests
import time
import random
import threading
import concurrent.futures
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from config.settings import UK_TLD_PATTERNS, EXCLUDED_DOMAINS, EXCLUDED_KEYWORDS
from src.utils.logger import collector_logger

class DirectoryCollector:
    """
    Collecteur d'URLs depuis multiple annuaires B2B avec threading
    Approche efficace multi-sources pour maximiser la collecte UK
    """
    
    def __init__(self):
        self.collected_urls = set()
        self.lock = threading.Lock()
        
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ]
        
        # Annuaires B2B UK (sources multiples)
        self.uk_directories = [
            'https://www.approvedbusiness.co.uk',
            'https://www.freeindex.co.uk', 
            'https://www.hotfrog.co.uk',
            'https://www.scoot.co.uk',
            'https://www.cylex-uk.co.uk',
            'https://www.touch-local.com',
            'https://www.find-open.co.uk',
            'https://www.opendi.co.uk',
            'https://www.businessesforsale.com',
            'https://www.startups.co.uk',
            'https://www.ukbusinessforums.co.uk',
            'https://www.companiesmadesimple.com',
        ]
        
        collector_logger.info(f"DirectoryCollector initialized - {len(self.uk_directories)} UK sources with threading")
    
    def collect_from_directories(self, max_results=200):
        """
        Collecte URLs depuis multiple annuaires avec threading parallèle
        """
        
        collector_logger.info(f"Starting threaded collection from {len(self.uk_directories)} UK directories (target: {max_results})")
        
        # Reset de la collection
        self.collected_urls.clear()
        
        # Lancement du scraping parallèle
        self._scrape_directories_parallel()
        
        # Conversion en format attendu
        final_urls = self._format_collected_urls()
        
        # Limitation au nombre demandé
        final_urls = final_urls[:max_results]
        
        collector_logger.info(f"✅ Threading collection completed: {len(final_urls)} UK URLs collected")
        
        return final_urls
    
    def _scrape_directories_parallel(self):
        """
        Scrape tous les annuaires en parallèle avec threading
        """
        
        def scrape_single_directory(directory_url):
            """Worker function pour scraper un annuaire"""
            try:
                collector_logger.info(f"📂 Threading scrape: {directory_url}")
                
                headers = {
                    'User-Agent': random.choice(self.user_agents),
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                    'Accept-Language': 'en-GB,en-US;q=0.9,en;q=0.8',
                    'Connection': 'keep-alive',
                }
                
                response = requests.get(directory_url, headers=headers, timeout=15)
                
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Collecte TOUS les liens UK de la page
                    uk_links = set()
                    for a in soup.find_all('a', href=True):
                        href = a.get('href', '')
                        
                        # Construction URL complète
                        if href.startswith('/'):
                            full_url = urljoin(directory_url, href)
                        elif href.startswith('http'):
                            full_url = href
                        else:
                            continue
                        
                        # Validation UK
                        if self._is_uk_business_url(full_url):
                            # Nettoyage URL
                            clean_url = full_url.split('?')[0].split('#')[0]
                            uk_links.add(clean_url)
                    
                    # Ajout thread-safe à la collection globale
                    with self.lock:
                        self.collected_urls.update(uk_links)
                        current_total = len(self.collected_urls)
                    
                    collector_logger.info(f"✅ {directory_url}: +{len(uk_links)} URLs | Total: {current_total}")
                    return len(uk_links)
                
                else:
                    collector_logger.warning(f"⚠️ {directory_url}: Status {response.status_code}")
                    return 0
                    
            except Exception as e:
                collector_logger.error(f"❌ Error scraping {directory_url}: {str(e)}")
                return 0
        
        # Exécution parallèle avec ThreadPoolExecutor
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            # Soumission de tous les jobs
            future_to_directory = {
                executor.submit(scrape_single_directory, directory): directory 
                for directory in self.uk_directories
            }
            
            # Attente des résultats
            for future in concurrent.futures.as_completed(future_to_directory):
                directory = future_to_directory[future]
                try:
                    urls_count = future.result()
                    collector_logger.info(f"🎯 Completed {directory}: {urls_count} URLs")
                except Exception as e:
                    collector_logger.error(f"❌ Thread error for {directory}: {str(e)}")
    
    def _is_uk_business_url(self, url):
        """
        Validation UK business (version efficace)
        """
        try:
            if not url or not url.startswith('http'):
                return False
                
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            
            # Vérification TLD UK
            if not ('.uk' in domain or '.co.uk' in domain):
                return False
            
            # Exclusions de base
            excluded_sites = [
                # Sites de l'annuaire lui-même
                'approvedbusiness', 'freeindex', 'hotfrog', 'scoot', 'cylex',
                'touch-local', 'find-open', 'opendi', 'businessesforsale',
                # Réseaux sociaux
                'facebook.com', 'twitter.com', 'linkedin.com', 'instagram.com',
                'youtube.com', 'google.com', 'microsoft.com',
                # Gouvernement (garder focus commercial)
                'gov.uk', 'nhs.uk', 'police.uk'
            ]
            
            if any(site in domain for site in excluded_sites):
                return False
            
            return True
            
        except Exception:
            return False
    
    def _format_collected_urls(self):
        """
        Convertit les URLs collectées au format attendu par le système
        """
        
        formatted_urls = []
        
        for url in self.collected_urls:
            try:
                domain = urlparse(url).netloc
                
                formatted_urls.append({
                    'url': url,
                    'title': f"UK Business - {domain}",
                    'domain': domain,
                    'source': 'multi_directories',
                    'snippet': 'Found via threaded directory scraping'
                })
                
            except Exception as e:
                collector_logger.warning(f"Error formatting URL {url}: {str(e)}")
                continue
        
        return formatted_urls
    
    def test_approved_business(self, category='general', max_results=20):
        """
        Test avec la nouvelle approche threading
        """
        
        collector_logger.info(f"Testing threaded multi-directory collection...")
        
        try:
            # Test avec limite réduite pour le test
            test_urls = self.collect_from_directories(max_results)
            
            if test_urls:
                collector_logger.info(f"✅ Threading test successful: {len(test_urls)} UK URLs found")
                
                # Affichage échantillon par source
                sources_count = {}
                for url_data in test_urls:
                    domain = url_data.get('domain', 'unknown')
                    sources_count[domain] = sources_count.get(domain, 0) + 1
                
                collector_logger.info(f"📊 Domains distribution:")
                for i, (domain, count) in enumerate(list(sources_count.items())[:10], 1):
                    collector_logger.info(f"  {i}. {domain} ({count} URLs)")
                
                return test_urls
            else:
                collector_logger.warning("⚠️ No URLs found with threading approach")
                return []
                
        except Exception as e:
            collector_logger.error(f"❌ Threading test failed: {str(e)}")
            return []
    
    def get_collection_stats(self):
        """
        Retourne les statistiques de la dernière collecte
        """
        
        stats = {
            'total_urls': len(self.collected_urls),
            'unique_domains': len(set(urlparse(url).netloc for url in self.collected_urls)),
            'sources_used': len(self.uk_directories)
        }
        
        return stats
    
    # Méthodes de compatibilité
    def collect_from_freeindex(self, keyword="business", location="london", max_results=20):
        """Compatibilité - redirige vers collection threading"""
        collector_logger.info("FreeIndex method called - redirecting to threaded collection")
        return self.collect_from_directories(max_results)
    
    def test_threading_performance(self, max_results=50):
        """
        Test de performance de l'approche threading
        """
        
        collector_logger.info("🚀 Testing threading performance...")
        
        start_time = time.time()
        urls = self.collect_from_directories(max_results)
        end_time = time.time()
        
        duration = end_time - start_time
        stats = self.get_collection_stats()
        
        collector_logger.info(f"⚡ Performance results:")
        collector_logger.info(f"  • Duration: {duration:.1f} seconds")
        collector_logger.info(f"  • URLs collected: {len(urls)}")
        collector_logger.info(f"  • Rate: {len(urls)/duration:.1f} URLs/second")
        collector_logger.info(f"  • Sources processed: {stats['sources_used']}")
        
        return {
            'duration': duration,
            'urls_count': len(urls),
            'rate': len(urls)/duration if duration > 0 else 0,
            'urls': urls
        }