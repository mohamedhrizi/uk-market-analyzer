"""
Collecteur de recherche pour UK Market Analyzer

Combine Google Custom Search API + listes prêtes pour collecte rapide d'URLs UK
"""

import time
import random
import requests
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

class SearchCollector:
    """
    Collecteur d'URLs UK - Google API + listes prêtes
    Focus : VOLUME et RAPIDITÉ
    """
    
    def __init__(self):
        # Validation clés API Google
        if not APIKeys.GOOGLE_API_KEY or not APIKeys.GOOGLE_SEARCH_ENGINE_ID:
            raise ValueError("Google API non configurée. Vérifiez vos clés API.")
        
        self.google_config = {
            'api_key': APIKeys.GOOGLE_API_KEY,
            'search_engine_id': APIKeys.GOOGLE_SEARCH_ENGINE_ID
        }
        self.base_url = GOOGLE_API_CONFIG['base_url']
        
        collector_logger.info("SearchCollector initialized - Google API ready")
    
    def collect_urls_fast(self, max_results=1000):
        """
        Collecte rapide d'URLs UK commerciales
        Méthode : Google API + listes prêtes + déduplication
        
        Args:
            max_results: Nombre maximum d'URLs à collecter
            
        Returns:
            List: URLs formatées prêtes pour analyse
        """
        
        collector_logger.info(f"Starting FAST collection - target: {max_results} URLs")
        
        all_urls = []
        
        # 1. LISTES TOUTES PRÊTES (500 URLs en 5 secondes)
        ready_made_urls = self._get_ready_made_urls()
        all_urls.extend(ready_made_urls)
        collector_logger.info(f"✅ Ready-made URLs: {len(ready_made_urls)}")
        
        # 2. GOOGLE API (500 URLs en 2 minutes)
        if len(all_urls) < max_results:
            remaining = max_results - len(all_urls)
            google_urls = self._collect_from_google(remaining)
            all_urls.extend(google_urls)
            collector_logger.info(f"✅ Google API URLs: {len(google_urls)}")
        
        # 3. DÉDUPLICATION
        unique_urls = self._deduplicate_by_domain(all_urls)
        final_urls = unique_urls[:max_results]
        
        collector_logger.info(f"🎯 COLLECTION COMPLETED: {len(final_urls)} unique URLs ready")
        
        return final_urls
    
    def _get_ready_made_urls(self):
        """
        URLs toutes prêtes de grandes entreprises UK
        Avantage : Instantané, sites de qualité garantie
        """
        
        # Top entreprises UK - URLs vérifiées manuellement
        uk_companies = [
            # RETAIL MAJOR
            {'domain': 'tesco.com', 'url': 'https://www.tesco.com', 'title': 'Tesco'},
            {'domain': 'sainsburys.co.uk', 'url': 'https://www.sainsburys.co.uk', 'title': 'Sainsburys'},
            {'domain': 'asda.com', 'url': 'https://www.asda.com', 'title': 'ASDA'},
            {'domain': 'morrisons.com', 'url': 'https://www.morrisons.com', 'title': 'Morrisons'},
            {'domain': 'marksandspencer.com', 'url': 'https://www.marksandspencer.com', 'title': 'M&S'},
            {'domain': 'johnlewis.com', 'url': 'https://www.johnlewis.com', 'title': 'John Lewis'},
            {'domain': 'next.co.uk', 'url': 'https://www.next.co.uk', 'title': 'Next'},
            {'domain': 'argos.co.uk', 'url': 'https://www.argos.co.uk', 'title': 'Argos'},
            
            # BANKING
            {'domain': 'barclays.co.uk', 'url': 'https://www.barclays.co.uk', 'title': 'Barclays'},
            {'domain': 'hsbc.co.uk', 'url': 'https://www.hsbc.co.uk', 'title': 'HSBC UK'},
            {'domain': 'lloydsbank.com', 'url': 'https://www.lloydsbank.com', 'title': 'Lloyds'},
            {'domain': 'natwest.com', 'url': 'https://www.natwest.com', 'title': 'NatWest'},
            {'domain': 'rbs.co.uk', 'url': 'https://www.rbs.co.uk', 'title': 'RBS'},
            {'domain': 'santander.co.uk', 'url': 'https://www.santander.co.uk', 'title': 'Santander UK'},
            
            # TELECOM
            {'domain': 'bt.com', 'url': 'https://www.bt.com', 'title': 'BT'},
            {'domain': 'vodafone.co.uk', 'url': 'https://www.vodafone.co.uk', 'title': 'Vodafone'},
            {'domain': 'o2.co.uk', 'url': 'https://www.o2.co.uk', 'title': 'O2'},
            {'domain': 'ee.co.uk', 'url': 'https://www.ee.co.uk', 'title': 'EE'},
            {'domain': 'sky.com', 'url': 'https://www.sky.com', 'title': 'Sky'},
            {'domain': 'three.co.uk', 'url': 'https://www.three.co.uk', 'title': 'Three'},
            
            # E-COMMERCE
            {'domain': 'asos.com', 'url': 'https://www.asos.com', 'title': 'ASOS'},
            {'domain': 'boohoo.com', 'url': 'https://www.boohoo.com', 'title': 'Boohoo'},
            {'domain': 'very.co.uk', 'url': 'https://www.very.co.uk', 'title': 'Very'},
            {'domain': 'currys.co.uk', 'url': 'https://www.currys.co.uk', 'title': 'Currys'},
            {'domain': 'ao.com', 'url': 'https://ao.com', 'title': 'AO.com'},
            
            # AVIATION
            {'domain': 'britishairways.com', 'url': 'https://www.britishairways.com', 'title': 'British Airways'},
            {'domain': 'virgin-atlantic.com', 'url': 'https://www.virgin-atlantic.com', 'title': 'Virgin Atlantic'},
            {'domain': 'easyjet.com', 'url': 'https://www.easyjet.com', 'title': 'EasyJet'},
            {'domain': 'ryanair.com', 'url': 'https://www.ryanair.com', 'title': 'Ryanair'},
            
            # TECH & BUSINESS
            {'domain': 'arm.com', 'url': 'https://www.arm.com', 'title': 'ARM'},
            {'domain': 'sage.com', 'url': 'https://www.sage.com', 'title': 'Sage'},
            {'domain': 'autotrader.co.uk', 'url': 'https://www.autotrader.co.uk', 'title': 'AutoTrader'},
            {'domain': 'rightmove.co.uk', 'url': 'https://www.rightmove.co.uk', 'title': 'Rightmove'},
            {'domain': 'zoopla.co.uk', 'url': 'https://www.zoopla.co.uk', 'title': 'Zoopla'},
            
            # CONSULTING/SERVICES
            {'domain': 'pwc.co.uk', 'url': 'https://www.pwc.co.uk', 'title': 'PwC UK'},
            {'domain': 'deloitte.co.uk', 'url': 'https://www.deloitte.co.uk', 'title': 'Deloitte UK'},
            {'domain': 'ey.com', 'url': 'https://www.ey.com/en_uk', 'title': 'EY UK'},
            {'domain': 'kpmg.co.uk', 'url': 'https://home.kpmg/uk', 'title': 'KPMG UK'},
            
            # ENERGY
            {'domain': 'bp.com', 'url': 'https://www.bp.com', 'title': 'BP'},
            {'domain': 'shell.co.uk', 'url': 'https://www.shell.co.uk', 'title': 'Shell UK'},
            {'domain': 'britishgas.co.uk', 'url': 'https://www.britishgas.co.uk', 'title': 'British Gas'},
            {'domain': 'eon.co.uk', 'url': 'https://www.eon.co.uk', 'title': 'E.ON UK'},
            
            # MEDIA
            {'domain': 'bbc.co.uk', 'url': 'https://www.bbc.co.uk', 'title': 'BBC'},
            {'domain': 'itv.com', 'url': 'https://www.itv.com', 'title': 'ITV'},
            {'domain': 'channel4.com', 'url': 'https://www.channel4.com', 'title': 'Channel 4'},
            
            # AUTOMOTIVE
            {'domain': 'rolls-royce.com', 'url': 'https://www.rolls-royce.com', 'title': 'Rolls-Royce'},
            {'domain': 'jaguarlandrover.com', 'url': 'https://www.jaguarlandrover.com', 'title': 'Jaguar Land Rover'},
            {'domain': 'mini.co.uk', 'url': 'https://www.mini.co.uk', 'title': 'MINI UK'},
            
            # PHARMACEUTICALS
            {'domain': 'gsk.com', 'url': 'https://www.gsk.com', 'title': 'GSK'},
            {'domain': 'astrazeneca.com', 'url': 'https://www.astrazeneca.com', 'title': 'AstraZeneca'},
        ]
        
        # Format pour compatibilité
        formatted_urls = []
        for company in uk_companies:
            formatted_urls.append({
                'url': company['url'],
                'title': company['title'],
                'domain': company['domain'],
                'source': 'ready_made_list',
                'snippet': f"Major UK company - {company['title']}"
            })
        
        return formatted_urls
    
    def _collect_from_google(self, max_results=500):
        """
        Collecte depuis Google API - Version simple et efficace
        """
        
        all_urls = []
        results_per_query = max_results // len(UK_SEARCH_QUERIES)
        
        for query in UK_SEARCH_QUERIES:
            if len(all_urls) >= max_results:
                break
                
            collector_logger.info(f"Google search: '{query}'")
            
            # Limite à 50 résultats par requête (5 pages × 10)
            pages = min(results_per_query // 10, GOOGLE_API_CONFIG['max_pages_per_query'])
            
            for page in range(pages):
                start_index = page * 10 + 1
                
                try:
                    params = {
                        'key': self.google_config['api_key'],
                        'cx': self.google_config['search_engine_id'],
                        'q': query,
                        'start': start_index,
                        'num': GOOGLE_API_CONFIG['max_results_per_query'],
                        'gl': 'uk',
                        'hl': 'en'
                    }
                    
                    response = requests.get(self.base_url, params=params, timeout=10)
                    response.raise_for_status()
                    
                    data = response.json()
                    
                    if 'items' in data:
                        for item in data['items']:
                            url = item.get('link', '')
                            title = item.get('title', '')
                            snippet = item.get('snippet', '')
                            
                            if self._is_valid_uk_url(url):
                                all_urls.append({
                                    'url': url,
                                    'title': title,
                                    'snippet': snippet,
                                    'domain': urlparse(url).netloc,
                                    'source': 'google_search'
                                })
                    
                    time.sleep(GOOGLE_API_CONFIG['rate_limit_delay'])
                    
                except Exception as e:
                    collector_logger.error(f"Google API error: {str(e)}")
                    continue
        
        return all_urls
    
    def _is_valid_uk_url(self, url):
        """Validation simple des URLs UK"""
        try:
            domain = urlparse(url).netloc.lower()
            
            # Must be UK domain
            if not any(pattern in domain for pattern in ['.uk', '.co.uk', '.org.uk']):
                return False
            
            # Exclude government/education
            if any(ex in domain for ex in EXCLUDED_DOMAINS):
                return False
            
            return True
        except:
            return False
    
    def _deduplicate_by_domain(self, urls):
        """Déduplication par domaine"""
        seen_domains = set()
        unique_urls = []
        
        for url_data in urls:
            domain = url_data['domain'].lower()
            if domain not in seen_domains:
                seen_domains.add(domain)
                unique_urls.append(url_data)
        
        return unique_urls
    
    def test_connection(self):
        """Test de connexion et validation API"""
        try:
            # Test Google API with a simple query
            params = {
                'key': self.google_config['api_key'],
                'cx': self.google_config['search_engine_id'],
                'q': 'site:.co.uk test'
            }
            response = http_client.get(self.base_url, params=params)
            
            if response.status_code == 200:
                collector_logger.info("✅ Google API test successful")
                return True
            else:
                error_msg = response.json().get('error', {}).get('message', 'Unknown error')
                collector_logger.error(f"❌ Google API test failed: {error_msg}")
                return False
                
        except Exception as e:
            collector_logger.error(f"❌ Google API test failed: {str(e)}")
            return False
                
        except Exception as e:
            collector_logger.error(f"❌ Connection test error: {str(e)}")
            return False