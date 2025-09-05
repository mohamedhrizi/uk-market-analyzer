"""
Directory collector for UK Market Analyzer
"""

import time
import random
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
from ..utils.logger import collector_logger
from ..utils.http_client import http_client
from config.settings import (
    UK_COMMERCIAL_TLD_PATTERNS,
    EXCLUDED_DOMAINS
)

class DirectoryCollector:
    """
    Collector for B2B directories and approved business lists
    """
    
    def __init__(self):
        # UK B2B directories to scrape
        self.directories = [
            {
                'name': 'UK Business Directory',
                'url': 'https://www.ukbusinessdirectory.co.uk/business-directory/',
                'selector': '.listing-item a'
            },
            {
                'name': 'Free Index',
                'url': 'https://www.freeindex.co.uk/categories/',
                'selector': '.company-listing a'
            },
            {
                'name': 'Thomson Local',
                'url': 'https://www.thomsonlocal.com/categories/',
                'selector': '.business-listing a'
            },
            {
                'name': 'Yell',
                'url': 'https://www.yell.com/browse/',
                'selector': '.businessCapsule a'
            }
        ]
        
        self.stats = {
            'unique_domains': 0,
            'sources_used': 0,
            'errors': 0
        }
        
        collector_logger.info("DirectoryCollector initialized")

    def collect_from_directories(self, max_results: int = 500) -> List[Dict]:
        """
        Collect URLs from multiple B2B directories using threads
        
        Args:
            max_results: Maximum number of URLs to collect
            
        Returns:
            List of URL data dictionaries
        """
        collector_logger.info(f"Starting directory collection - target: {max_results} URLs")
        
        all_urls = []
        with ThreadPoolExecutor(max_workers=4) as executor:
            future_to_dir = {
                executor.submit(self._scrape_directory, directory): directory
                for directory in self.directories
            }
            
            for future in as_completed(future_to_dir):
                directory = future_to_dir[future]
                try:
                    urls = future.result()
                    if urls:
                        all_urls.extend(urls)
                        self.stats['sources_used'] += 1
                        collector_logger.info(f"✓ {directory['name']}: {len(urls)} URLs collected")
                except Exception as e:
                    self.stats['errors'] += 1
                    collector_logger.error(f"✗ {directory['name']} error: {str(e)}")
        
        # Remove duplicates
        unique_urls = self._deduplicate_urls(all_urls)
        self.stats['unique_domains'] = len(unique_urls)
        
        collector_logger.info(f"Directory collection complete: {len(unique_urls)} unique URLs")
        return unique_urls[:max_results]

    def _scrape_directory(self, directory: Dict) -> List[Dict]:
        """
        Scrape a single directory
        """
        try:
            urls = []
            response = http_client.get(directory['url'])
            soup = BeautifulSoup(response.text, 'html.parser')
            
            for link in soup.select(directory['selector']):
                url = link.get('href', '')
                if not url:
                    continue
                    
                # Ensure absolute URL
                if not url.startswith('http'):
                    url = urljoin(directory['url'], url)
                
                domain = urlparse(url).netloc.lower()
                
                # Apply filters
                if any(pattern in domain for pattern in UK_COMMERCIAL_TLD_PATTERNS):
                    if domain not in EXCLUDED_DOMAINS:
                        url_data = {
                            'url': url,
                            'domain': domain,
                            'title': link.get_text(strip=True),
                            'source': f"directory_{directory['name']}".lower(),
                            'query': None
                        }
                        urls.append(url_data)
            
            # Random delay between 1-3 seconds
            time.sleep(random.uniform(1, 3))
            return urls
            
        except Exception as e:
            collector_logger.error(f"Error scraping {directory['name']}: {str(e)}")
            return []

    def _deduplicate_urls(self, urls: List[Dict]) -> List[Dict]:
        """
        Remove duplicate URLs based on domain
        """
        seen_domains = set()
        unique_urls = []
        
        for url_data in urls:
            domain = url_data['domain']
            if domain not in seen_domains:
                seen_domains.add(domain)
                unique_urls.append(url_data)
        
        return unique_urls
        
    def get_collection_stats(self) -> Dict:
        """Get collection statistics"""
        return self.stats
