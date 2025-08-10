# src/analyzers/email_finder_real.py
"""
Extracteur d'emails par scraping réel pour UK Market Analyzer

Scraping multi-pages avec validation stricte des emails business
"""

import re
import time
import random
import requests
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from ..utils.logger import analyzer_logger
from ..utils.http_client import http_client
from config.settings import (
    EMAIL_PRIORITY_PAGES,
    EXCLUDED_EMAIL_PATTERNS,
    GENERIC_EMAIL_DOMAINS,
    SCRAPING_CONFIG
)

class EmailFinderReal:
    """
    Email Finder par scraping réel - Validation stricte business
    Focus : QUALITÉ et STABILITÉ sans dépendance API externe
    """
    
    def __init__(self):
        # Pattern regex robuste pour emails
        self.email_pattern = re.compile(
            r'\b[A-Za-z0-9]([A-Za-z0-9._%-]*[A-Za-z0-9])?@[A-Za-z0-9]([A-Za-z0-9.-]*[A-Za-z0-9])?\.[A-Za-z]{2,}\b'
        )
        
        # Configuration Hunter.io
        from config.api_keys import api_keys
        self.hunter_config = api_keys.get_hunter_config()
        self.hunter_base_url = "https://api.hunter.io/v2"
        
        analyzer_logger.info("EmailFinderReal initialized - Hybrid mode (Hunter.io + Scraping)")
    
    def find_emails_batch(self, urls_data, max_workers=3, strategy='hybrid'):
        """
        Traitement par batch - Stratégie hybride Hunter.io + Scraping
        
        Args:
            urls_data: Liste de dictionnaires avec URLs
            max_workers: Nombre de workers (limité pour éviter surcharge)
            strategy: 'hybrid', 'hunter-only', 'scraping-only'
            
        Returns:
            List: Résultats d'analyse avec emails trouvés
        """
        
        analyzer_logger.info(f"Starting HYBRID email extraction: {len(urls_data)} URLs (strategy: {strategy})")
        
        results = []
        
        for i, url_data in enumerate(urls_data, 1):
            url = url_data['url']
            domain = url_data.get('domain', self._extract_domain(url))
            
            # Délai entre requêtes pour éviter surcharge
            if i > 1:
                time.sleep(random.uniform(0.5, 2.0))
            
            # Extraction emails pour ce site selon la stratégie
            result = self._extract_emails_single_site(url, domain, strategy)
            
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
                analyzer_logger.info(f"Progress: {i}/{len(urls_data)} | {sites_with_emails} sites with emails | {emails_found} total emails")
        
        # Statistiques finales
        total_emails = sum(len(r['emails']) for r in results)
        sites_with_emails = sum(1 for r in results if r['emails'])
        success_rate = (sites_with_emails / len(results)) * 100 if results else 0
        
        # Statistiques par source
        hunter_used = sum(1 for r in results if r['source'] == 'hunter_api')
        scraping_used = sum(1 for r in results if r['source'] == 'real_scraping')
        
        analyzer_logger.info(f"✅ HYBRID extraction completed: {sites_with_emails}/{len(results)} sites ({success_rate:.1f}% success) | {total_emails} emails")
        analyzer_logger.info(f"📊 Sources: Hunter.io={hunter_used}, Scraping={scraping_used}")
        
        return results
    
    def _extract_emails_single_site(self, url, domain, strategy='hybrid'):
        """
        Extraction emails d'un seul site - Stratégie hybride Hunter.io + Scraping
        """
        
        if strategy == 'hunter-only':
            return self._extract_with_hunter_only(domain)
        elif strategy == 'scraping-only':
            return self._extract_with_scraping_only(url, domain)
        else:  # hybrid
            return self._extract_with_hybrid_strategy(url, domain)
    
    def _extract_with_hunter_only(self, domain):
        """Extraction emails via Hunter.io uniquement"""
        hunter_emails = self._get_emails_from_hunter(domain)
        
        return {
            'emails': hunter_emails,
            'email_count': len(hunter_emails),
            'source': 'hunter_api',
            'confidence': 95 if hunter_emails else 0,
            'pages_checked': 0
        }
    
    def _extract_with_scraping_only(self, url, domain):
        """Extraction emails via scraping uniquement"""
        return self._extract_emails_single_site_original(url, domain)
    
    def _extract_with_hybrid_strategy(self, url, domain):
        """Stratégie hybride : Hunter.io prioritaire + scraping fallback"""
        
        # 1. ESSAYER HUNTER.IO D'ABORD (plus fiable)
        if self.hunter_config['enabled']:
            hunter_emails = self._get_emails_from_hunter(domain)
            if hunter_emails:
                analyzer_logger.info(f"✅ Hunter.io: {len(hunter_emails)} emails found for {domain}")
                return {
                    'emails': hunter_emails,
                    'email_count': len(hunter_emails),
                    'source': 'hunter_api',
                    'confidence': 95,
                    'pages_checked': 0
                }
        
        # 2. FALLBACK : Scraping si Hunter.io échoue
        analyzer_logger.info(f"🔄 Hunter.io failed, trying scraping for {domain}")
        return self._extract_emails_single_site_original(url, domain)
    
    def _get_emails_from_hunter(self, domain):
        """Récupération emails via Hunter.io API"""
        
        try:
            url = f"{self.hunter_base_url}/domain-search"
            params = {
                'domain': domain,
                'api_key': self.hunter_config['api_key'],
                'limit': 10
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('data', {}).get('emails'):
                    emails = []
                    for email_data in data['data']['emails']:
                        email = email_data.get('value')
                        confidence = email_data.get('confidence', 0)
                        
                        if email and confidence >= 50:  # Seulement bonne confidence
                            emails.append(email)
                    
                    return emails
            
            return []
            
        except Exception as e:
            analyzer_logger.error(f"Hunter.io error for {domain}: {str(e)}")
            return []
    
    def _extract_emails_single_site_original(self, url, domain):
        """Méthode originale de scraping (renommée)"""
        
        all_emails = set()
        pages_checked = 0
        max_pages = SCRAPING_CONFIG['max_pages_per_site']
        
        analyzer_logger.debug(f"Extracting emails from: {domain}")
        
        for page_path in EMAIL_PRIORITY_PAGES:
            if pages_checked >= max_pages:
                break
            
            try:
                # Construction URL
                if page_path == '/':
                    target_url = url
                else:
                    base_url = f"https://{domain}" if not url.startswith('http') else url.split('/')[0] + '//' + domain
                    target_url = urljoin(base_url, page_path)
                
                # Requête HTTP réelle
                response = http_client.get(target_url)
                
                if response and response.status_code == 200:
                    # Parsing HTML
                    soup = BeautifulSoup(response.content, 'html.parser')
                    page_emails = self._extract_emails_from_page(soup, target_url)
                    
                    if page_emails:
                        all_emails.update(page_emails)
                        analyzer_logger.debug(f"Found {len(page_emails)} emails on {page_path}")
                        
                        # Si on trouve assez d'emails, on peut s'arrêter
                        if len(all_emails) >= 3:
                            break
                
                pages_checked += 1
                
            except Exception as e:
                analyzer_logger.debug(f"Error on {page_path}: {str(e)}")
                continue
        
        # Validation et nettoyage final STRICT
        valid_emails = []
        for email in all_emails:
            if self._is_valid_business_email(email, domain):
                valid_emails.append(email.lower().strip())
        
        # Suppression doublons
        valid_emails = list(set(valid_emails))
        
        # Calcul confidence basé sur nombre d'emails et source
        confidence = self._calculate_confidence(valid_emails, pages_checked)
        
        if valid_emails:
            analyzer_logger.debug(f"✅ {domain}: {len(valid_emails)} valid emails found")
        else:
            analyzer_logger.debug(f"⚠️ {domain}: No valid emails found")
        
        return {
            'emails': valid_emails,
            'email_count': len(valid_emails),
            'source': 'real_scraping',
            'confidence': confidence,
            'pages_checked': pages_checked
        }
    
    def _extract_emails_from_page(self, soup, url):
        """
        Extraction emails d'une page HTML - Techniques multiples
        """
        
        emails = set()
        
        # 1. Recherche dans le texte visible
        text_content = soup.get_text(' ', strip=True)
        for match in re.finditer(self.email_pattern, text_content):
            emails.add(match.group(0))
        
        # 2. Liens mailto
        for link in soup.find_all('a', href=re.compile(r'^mailto:', re.I)):
            href = link.get('href', '')
            if href.lower().startswith('mailto:'):
                email = href[7:].split('?')[0].split('&')[0]
                if self._is_valid_email_format(email):
                    emails.add(email)
        
        # 3. Attributs data-* et autres
        for attr_name in ['data-email', 'data-mail', 'data-contact']:
            for elem in soup.find_all(attrs={attr_name: True}):
                value = elem.get(attr_name, '')
                for match in re.finditer(self.email_pattern, value):
                    emails.add(match.group(0))
        
        # 4. Patterns obfusqués simples
        # email [at] domain [dot] com
        obfuscated_text = text_content.lower()
        
        # Pattern: word [at] word [dot] word
        at_pattern = r'([a-z0-9._-]+)\s*\[at\]\s*([a-z0-9.-]+)\s*\[dot\]\s*([a-z]{2,})'
        for match in re.finditer(at_pattern, obfuscated_text):
            deobfuscated = f"{match.group(1)}@{match.group(2)}.{match.group(3)}"
            if self._is_valid_email_format(deobfuscated):
                emails.add(deobfuscated)
        
        # 5. JavaScript simple (pas de parsing complexe)
        for script in soup.find_all('script'):
            if script.string:
                for match in re.finditer(self.email_pattern, script.string):
                    email = match.group(0)
                    if self._is_valid_email_format(email):
                        emails.add(email)
        
        return emails
    
    def _is_valid_email_format(self, email):
        """Validation basique format email"""
        if not email or len(email) < 5 or len(email) > 100:
            return False
        
        if '@' not in email or '.' not in email:
            return False
        
        return bool(self.email_pattern.match(email))
    
    def _is_valid_business_email(self, email, domain):
        """
        Validation STRICTE email business - Rejette TOUS patterns suspects
        """
        
        if not self._is_valid_email_format(email):
            return False
        
        email_lower = email.lower()
        
        # 1. Exclusions strictes patterns suspects
        for pattern in EXCLUDED_EMAIL_PATTERNS:
            if pattern in email_lower:
                return False
        
        # 2. Vérification domaine email
        try:
            email_domain = email.split('@')[1].lower()
            
            # Exclusion domaines génériques
            if email_domain in GENERIC_EMAIL_DOMAINS:
                return False
            
            # Vérification cohérence avec le domaine du site
            if domain and not self._is_domain_consistent(email_domain, domain):
                return False
            
        except IndexError:
            return False
        
        # 3. Validation supplémentaire
        if self._is_test_email(email_lower):
            return False
        
        return True
    
    def _is_domain_consistent(self, email_domain, site_domain):
        """
        Vérifie la cohérence entre le domaine email et le domaine du site
        """
        
        # Extraction du domaine principal
        site_main = site_domain.split('.')[0] if '.' in site_domain else site_domain
        
        # L'email doit être du même domaine ou d'un sous-domaine
        return email_domain == site_domain or email_domain.endswith('.' + site_domain)
    
    def _is_test_email(self, email):
        """
        Détection emails de test/exemple
        """
        
        test_patterns = [
            'test', 'example', 'sample', 'demo', 'placeholder',
            'your-email', 'email@domain', 'name@company',
            'user@', 'admin@', 'root@', 'system@',
            'feedback@', 'support@example', 'help@example'
        ]
        
        return any(pattern in email for pattern in test_patterns)
    
    def _calculate_confidence(self, emails, pages_checked):
        """Calcul score de confiance réaliste"""
        
        if not emails:
            return 0
        
        base_score = 30  # Base pour scraping seul
        
        # Bonus pour nombre d'emails
        if len(emails) >= 3:
            base_score += 20
        elif len(emails) >= 2:
            base_score += 10
        
        # Bonus pour pages multiples
        if pages_checked >= 2:
            base_score += 10
        
        # Bonus pour cohérence domaine
        domain_consistent = sum(1 for email in emails if '@' in email and '.' in email)
        if domain_consistent > 0:
            base_score += 10
        
        return min(70, base_score)  # Max 70% pour scraping seul
    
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
    
    def test_functionality(self):
        """Test de fonctionnalité avec validation stricte"""
        test_text = "Contact us at test@example.com or support@test.co.uk"
        emails = self._extract_emails_from_page(BeautifulSoup(test_text, 'html.parser'), "test.com")
        
        # Avec validation stricte, aucun email ne devrait passer
        valid_emails = [email for email in emails if self._is_valid_business_email(email, "test.com")]
        
        analyzer_logger.info(f"Test functionality: {len(emails)} raw emails, {len(valid_emails)} valid emails")
        return len(valid_emails) == 0  # Aucun email de test ne doit passer
