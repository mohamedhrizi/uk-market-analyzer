# src/collectors/directory_collector.py
import requests
import time
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from src.utils.logger import collector_logger
from config.settings import UK_TLD_PATTERNS
import random

class DirectoryCollector:
    """Collecteur d'URLs d'entreprises UK depuis FreeIndex.co.uk"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-GB,en-US;q=0.9,en;q=0.8',
            'Connection': 'keep-alive',
        })
        collector_logger.info("DirectoryCollector initialized for UK business analysis")
    
    def collect_from_freeindex(self, keyword="software company", location="london", max_results=20):
        """Collecte entreprises UK depuis FreeIndex.co.uk"""
        collector_logger.info(f"Starting FreeIndex collection: {keyword} in {location}")
        
        all_urls = []
        
        # URL de recherche FreeIndex
        search_url = f"https://www.freeindex.co.uk/searchresults.htm?k={keyword}&l={location}"
        
        try:
            collector_logger.info(f"Fetching search page: {search_url}")
            
            # Délai anti-détection
            time.sleep(random.uniform(2, 4))
            
            response = self.session.get(search_url, timeout=15)
            
            if response.status_code == 200:
                collector_logger.info("Search page retrieved successfully")
                
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Extraire les liens profil d'entreprises
                profile_links = []
                listings = soup.find_all('div', class_='listing')
                
                collector_logger.info(f"Found {len(listings)} business listings")
                
                for listing in listings[:max_results]:
                    # Extraire le lien profil
                    name_element = listing.find('div', class_='listing_name')
                    if name_element:
                        link_element = name_element.find('a', href=True)
                        if link_element:
                            profile_url = urljoin("https://www.freeindex.co.uk", link_element['href'])
                            business_name = link_element.get_text(strip=True)
                            
                            profile_links.append({
                                'profile_url': profile_url,
                                'business_name': business_name
                            })
                            
                            collector_logger.info(f"Found business: {business_name}")
                
                collector_logger.info(f"Extracted {len(profile_links)} profile links")
                
                # Visiter chaque profil pour extraire le site web
                for i, profile_data in enumerate(profile_links):
                    collector_logger.info(f"Processing profile {i+1}/{len(profile_links)}: {profile_data['business_name']}")
                    
                    website_url = self._extract_website_from_profile(profile_data['profile_url'])
                    
                    if website_url and self._is_valid_uk_url(website_url):
                        all_urls.append({
                            'url': website_url,
                            'title': profile_data['business_name'],
                            'domain': urlparse(website_url).netloc,
                            'source': 'freeindex',
                            'query': f"{keyword} {location}"
                        })
                        collector_logger.info(f"Added valid UK business website: {website_url}")
                    
                    # Délai entre profils pour éviter surcharge
                    time.sleep(random.uniform(1, 2))
                
            else:
                collector_logger.error(f"Search failed with status {response.status_code}")
                
        except Exception as e:
            collector_logger.error(f"Error during FreeIndex collection: {str(e)}")
        
        collector_logger.info(f"FreeIndex collection completed: {len(all_urls)} business URLs found")
        return all_urls
    
    def _extract_website_from_profile(self, profile_url):
        """Extraire le site web depuis la page profil d'entreprise"""
        try:
            # Délai avant requête profil
            time.sleep(random.uniform(1, 2))
            
            response = self.session.get(profile_url, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Chercher le site web dans différents endroits possibles
                website_selectors = [
                    'a[href*="http"]:not([href*="freeindex"])',  # Liens externes
                    '.website a',                                 # Section website
                    '.contact-website a',                        # Contact section
                    'a[target="_blank"]:not([href*="freeindex"])'# Liens externes
                ]
                
                for selector in website_selectors:
                    website_elements = soup.select(selector)
                    for element in website_elements:
                        href = element.get('href', '')
                        if href and self._is_external_website(href):
                            collector_logger.info(f"Found website in profile: {href}")
                            return href
                
                # Si pas trouvé dans les liens, chercher dans le texte
                text_content = soup.get_text()
                import re
                url_pattern = r'https?://(?:[-\w.])+\.(?:co\.uk|org\.uk|gov\.uk|ac\.uk)'
                urls_in_text = re.findall(url_pattern, text_content)
                
                for url in urls_in_text:
                    if self._is_external_website(url):
                        collector_logger.info(f"Found website in text: {url}")
                        return url
                
                collector_logger.info(f"No website found in profile: {profile_url}")
                return None
                
            else:
                collector_logger.warning(f"Failed to fetch profile: {profile_url} (status {response.status_code})")
                return None
                
        except Exception as e:
            collector_logger.error(f"Error extracting website from profile {profile_url}: {str(e)}")
            return None
    
    def _is_external_website(self, url):
        """Vérifier si c'est un site web externe valide"""
        if not url or 'freeindex' in url.lower():
            return False
        
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            
            # Exclusions
            excluded_domains = ['facebook.com', 'twitter.com', 'linkedin.com', 'instagram.com', 'youtube.com']
            if any(excluded in domain for excluded in excluded_domains):
                return False
            
            return domain.endswith(tuple(UK_TLD_PATTERNS))
            
        except:
            return False
    
    def _is_valid_uk_url(self, url):
        """Vérifie si l'URL est un site UK valide"""
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            return any(domain.endswith(tld) for tld in UK_TLD_PATTERNS)
        except:
            return False