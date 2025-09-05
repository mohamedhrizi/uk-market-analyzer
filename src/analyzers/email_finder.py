# EMPLACEMENT: src/analyzers/email_finder.py
# Version hybride - Combine scraping et Hunter.io

import requests
import re
import time
import random
import os
from typing import Dict, List, Optional
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from src.utils.logger import collector_logger
from src.utils.http_client import http_client
from config.api_keys import APIKeys

class EmailFinder:
    """
    Email Finder hybride - Combine scraping direct et Hunter.io
    Pour une couverture maximale et des données enrichies
    """
    
    def __init__(self):
        # Initialize Hunter.io configuration
        self.hunter_api_key = APIKeys.HUNTER_API_KEY
        self.hunter_base_url = "https://api.hunter.io/v2"
        
        # Pattern regex robuste pour emails
        self.email_pattern = re.compile(
            r'\b[A-Za-z0-9]([A-Za-z0-9._%-]*[A-Za-z0-9])?@[A-Za-z0-9]([A-Za-z0-9.-]*[A-Za-z0-9])?\.[A-Za-z]{2,}\b'
        )
        
        # Pages prioritaires pour trouver des emails
        self.target_pages = [
            '/',           # Homepage
            '/contact',    # Contact page
            '/about',      # About page
            '/contact-us', # Contact us
            '/team',       # Team page
            '/staff'       # Staff page
        ]
        
        mode = "hybrid" if self.hunter_api_key else "scraping only"
        collector_logger.info(f"EmailFinder initialized - Mode: {mode}")
    
    def find_emails_batch(self, urls_data, max_workers=3):
        """
        Traitement par batch - Simple et efficace
        
        Args:
            urls_data: Liste de dictionnaires avec URLs
            max_workers: Nombre de workers (limité pour éviter surcharge)
            
        Returns:
            List: Résultats d'analyse avec emails trouvés
        """
        
        collector_logger.info(f"Starting batch email extraction: {len(urls_data)} URLs")
        
        results = []
        
        for i, url_data in enumerate(urls_data, 1):
            url = url_data['url']
            domain = url_data.get('domain', self._extract_domain(url))
            
            # Délai entre requêtes pour éviter surcharge
            if i > 1:
                time.sleep(random.uniform(0.5, 2.0))
            
            # Extraction emails pour ce site
            result = self._extract_emails_single_site(url, domain)
            
            # Ajout métadonnées
            result.update({
                'url': url,
                'domain': domain,
                'processed_at': time.strftime('%Y-%m-%d %H:%M:%S'),
                'title': url_data.get('title', ''),
                'source_data': url_data.get('source', 'unknown')
            })
            
            results.append(result)
            
            # Log progress
            if i % 10 == 0:
                emails_found = sum(len(r['emails']) for r in results)
                sites_with_emails = sum(1 for r in results if r['emails'])
                collector_logger.info(f"Progress: {i}/{len(urls_data)} | {sites_with_emails} sites with emails | {emails_found} total emails")
        
        # Statistiques finales
        total_emails = sum(len(r['emails']) for r in results)
        sites_with_emails = sum(1 for r in results if r['emails'])
        success_rate = (sites_with_emails / len(results)) * 100 if results else 0
        
        collector_logger.info(f"✅ Batch completed: {sites_with_emails}/{len(results)} sites ({success_rate:.1f}% success) | {total_emails} emails")
        
        return results
    
    def batch_find_emails(self, urls_data, max_workers=3):
        """
        Process multiple URLs in batch
        
        Args:
            urls_data: List of dictionaries with URLs
            max_workers: Number of workers for parallel processing
            
        Returns:
            List of dictionaries with email data
        """
        collector_logger.info(f"Starting batch email extraction for {len(urls_data)} URLs")
        
        results = []
        for url_data in urls_data:
            url = url_data['url']
            domain = url_data.get('domain', urlparse(url).netloc)
            
            # Add delay between requests
            time.sleep(random.uniform(1, 3))
            
            try:
                result = self._extract_emails_single_site(url, domain)
                results.append(result)
                
                # Log progress
                if result['emails']:
                    collector_logger.info(f"✓ {domain}: {len(result['emails'])} emails found ({result['source']})")
                else:
                    collector_logger.info(f"✗ {domain}: No emails found")
                    
            except Exception as e:
                collector_logger.error(f"Error processing {domain}: {str(e)}")
                results.append({
                    'domain': domain,
                    'url': url,
                    'emails': [],
                    'error': str(e),
                    'processed_at': time.strftime('%Y-%m-%d %H:%M:%S'),
                    'confidence': 'none',
                    'source': 'error'
                })
        
        return results
    
    def _extract_emails_single_site(self, url, domain):
        """
        Extract emails from a single site using both scraping and Hunter.io
        """
        result = {
            'emails': set(),
            'sources': {
                'scraping': [],
                'hunter': []
            },
            'metadata': {},
            'error': None,
            'domain': domain,
            'url': url,
            'processed_at': time.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # 1. Web Scraping
        try:
            scraped_emails = self._scrape_emails_from_site(url)
            result['emails'].update(scraped_emails)
            result['sources']['scraping'] = list(scraped_emails)
        except Exception as e:
            result['error'] = f"Scraping error: {str(e)}"
        
        # 2. Hunter.io API (if available)
        if self.hunter_api_key:
            try:
                # Call Hunter.io domain search API
                params = {
                    'domain': domain,
                    'api_key': self.hunter_api_key
                }
                response = http_client.get(f"{self.hunter_base_url}/domain-search", params=params)
                hunter_data = response.json().get('data', {})
                
                if hunter_data and 'emails' in hunter_data:
                    hunter_emails = {email['value'] for email in hunter_data['emails']}
                    result['emails'].update(hunter_emails)
                    result['sources']['hunter'] = list(hunter_emails)
                    
                    # Add metadata from Hunter.io
                    result['metadata'] = {
                        'pattern': hunter_data.get('pattern'),
                        'organization': hunter_data.get('organization'),
                        'domain_score': hunter_data.get('domain_score'),
                        'disposable': hunter_data.get('disposable'),
                        'webmail': hunter_data.get('webmail')
                    }
                    
                    # Process email details
                    result['email_details'] = [
                        {
                            'email': email['value'],
                            'type': email.get('type'),
                            'position': email.get('position'),
                            'confidence': email.get('confidence'),
                            'first_name': email.get('first_name'),
                            'last_name': email.get('last_name'),
                            'department': email.get('department')
                        }
                        for email in hunter_data.get('emails', [])
                    ]
                    
            except Exception as e:
                if 'limit exceeded' in str(e).lower():
                    collector_logger.warning(f"Hunter.io rate limit exceeded for {domain}")
                else:
                    collector_logger.error(f"Hunter.io API error for {domain}: {str(e)}")
        
        # Convert emails set to sorted list and add confidence score
        result['emails'] = sorted(list(result['emails']))
        result['confidence'] = 'high' if result['sources']['hunter'] else 'medium' if result['sources']['scraping'] else 'low'
        result['source'] = 'hybrid' if result['sources']['hunter'] and result['sources']['scraping'] else 'hunter' if result['sources']['hunter'] else 'scraping'
        
        return result
        
    def _scrape_emails_from_site(self, base_url):
        """
        Scrape emails from a website by checking multiple pages
        """
        emails = set()
        visited = set()
        
        # Get base domain for internal link validation
        base_domain = urlparse(base_url).netloc
        
        # Start with target pages
        to_visit = [urljoin(base_url, path) for path in self.target_pages]
        
        for url in to_visit:
            if url in visited:
                continue
                
            visited.add(url)
            
            try:
                # Random delay and user agent
                time.sleep(random.uniform(1, 3))
                headers = {'User-Agent': random.choice(self.user_agents)}
                
                # Fetch and parse page
                response = requests.get(url, headers=headers, timeout=10)
                response.raise_for_status()
                
                # Extract emails from page content
                page_emails = self._extract_emails_from_text(response.text)
                emails.update(page_emails)
                
                # Parse HTML for additional emails
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Check mailto links
                for link in soup.find_all('a', href=True):
                    href = link['href']
                    if href.startswith('mailto:'):
                        email = href[7:].split('?')[0]  # Remove mailto: and parameters
                        if self._is_valid_email(email):
                            emails.add(email)
                
            except Exception as e:
                collector_logger.warning(f"Error scraping {url}: {str(e)}")
                continue
        
        return emails
        
    def _extract_emails_from_text(self, text):
        """Extract emails from text content"""
        return set(email.lower() for email in self.email_pattern.findall(text))
        
    def _is_valid_email(self, email):
        """Validate email format and domain"""
        return bool(self.email_pattern.match(email))
    
    def _extract_domain(self, url):
        """Extrait le domaine de l'URL"""
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            if domain.startswith('www.'):
                domain = domain[4:]
            return domain
        except:
            return url.replace('https://', '').replace('http://', '').split('/')[0]

# UTILISATION:
# from src.analyzers.email_finder import SimpleEmailFinder
# finder = SimpleEmailFinder()
# results = finder.find_emails_batch(urls_data)
# 
# RÉSULTAT ATTENDU:
# - 30-40% de taux de succès (sans API externe)
# - 2-4 emails par site en moyenne
# - ~8 secondes par site 
# - Stable et sans limite de quotas
# - Format: [{'emails': ['email1', 'email2'], 'confidence': 60, ...}]