import requests
import re
import time
import random
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from src.utils.logger import collector_logger, error_logger

class EmailFinder:
    """
    Email Finder optimisé - Scraping intelligent avancé
    Contournement anti-bot, rotation User-Agent, patterns améliorés
    """
    
    def __init__(self):
        # Pattern regex amélioré pour emails
        self.email_pattern = re.compile(
            r'\b[A-Za-z0-9]([A-Za-z0-9._-]*[A-Za-z0-9])?@[A-Za-z0-9]([A-Za-z0-9.-]*[A-Za-z0-9])?\.[A-Za-z]{2,}\b'
        )
        
        # Rotation User-Agents (anti-détection)
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:120.0) Gecko/20100101 Firefox/120.0'
        ]
        
        # Pages à essayer pour trouver emails (ordre de priorité)
        self.contact_pages = [
            '/',           # Page principale
            '/contact',    # Contact standard
            '/contact-us', # Contact US
            '/about',      # À propos
            '/about-us',   # About us
            '/team',       # Équipe
            '/staff',      # Personnel
            '/footer',     # Footer
            '/imprint',    # Mentions légales
            '/legal',      # Légal
        ]
        
        collector_logger.info("EmailFinder (optimized scraping) initialized")
    
    def find_emails(self, url, domain=None):
        """
        Trouve des emails avec scraping optimisé anti-bot
        """
        
        if not domain:
            domain = self._extract_domain(url)
        
        collector_logger.info(f"🔍 Smart extracting emails from {domain}")
        
        # Scraping intelligent avec multiples stratégies
        emails = self._smart_scrape_website(url, domain)
        
        if emails:
            collector_logger.info(f"✅ Found {len(emails)} emails on {domain}")
            return {
                'emails': emails,
                'source': 'smart_scraping',
                'confidence': 75
            }
        else:
            collector_logger.info(f"⚠️ No emails found on {domain}")
            return {
                'emails': [],
                'source': 'none',
                'confidence': 0
            }
    
    def _smart_scrape_website(self, url, domain):
        """
        Scraping intelligent avec contournement anti-bot
        """
        
        all_emails = set()
        pages_tried = 0
        max_pages = 5  # Limite pour performance
        
        for page_path in self.contact_pages:
            if pages_tried >= max_pages:
                break
                
            try:
                # Construction URL intelligente
                if page_path == '/':
                    target_url = url
                else:
                    target_url = urljoin(url, page_path)
                
                collector_logger.debug(f"Trying page: {target_url}")
                
                # Scraping avec anti-détection
                page_emails = self._scrape_page_smart(target_url, domain)
                
                if page_emails:
                    all_emails.update(page_emails)
                    collector_logger.debug(f"Found {len(page_emails)} emails on {page_path}")
                    
                    # Si on trouve assez d'emails, on peut s'arrêter
                    if len(all_emails) >= 3:
                        break
                
                pages_tried += 1
                
                # Délai aléatoire anti-détection
                time.sleep(random.uniform(0.5, 1.5))
                
            except Exception as e:
                collector_logger.debug(f"Error on page {page_path}: {str(e)}")
                continue
        
        # Nettoyage et validation finale
        valid_emails = []
        for email in all_emails:
            if self._is_valid_business_email(email, domain):
                valid_emails.append(email.lower().strip())
        
        return valid_emails
    
    def _scrape_page_smart(self, url, domain):
        """
        Scrape une page avec techniques anti-détection
        """
        
        emails = set()
        
        # Stratégie 1: HTTPS normal
        try:
            emails_found = self._try_scrape_with_headers(url, self._get_smart_headers(domain))
            emails.update(emails_found)
            if emails_found:
                return emails  # Succès, on retourne
        except Exception as e:
            collector_logger.debug(f"HTTPS failed: {str(e)}")
        
        # Stratégie 2: HTTP fallback (si HTTPS bloqué)
        if url.startswith('https://'):
            try:
                http_url = url.replace('https://', 'http://')
                emails_found = self._try_scrape_with_headers(http_url, self._get_smart_headers(domain))
                emails.update(emails_found)
                if emails_found:
                    return emails
            except Exception as e:
                collector_logger.debug(f"HTTP fallback failed: {str(e)}")
        
        # Stratégie 3: Mobile User-Agent (souvent moins bloqué)
        try:
            mobile_headers = self._get_mobile_headers()
            emails_found = self._try_scrape_with_headers(url, mobile_headers)
            emails.update(emails_found)
        except Exception as e:
            collector_logger.debug(f"Mobile UA failed: {str(e)}")
        
        return emails
    
    def _try_scrape_with_headers(self, url, headers):
        """
        Tentative de scraping avec headers spécifiques
        """
        
        emails = set()
        
        response = requests.get(
            url, 
            headers=headers,
            timeout=12,
            allow_redirects=True,
            verify=False  # Ignore SSL pour certains sites
        )
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            emails = self._extract_emails_advanced(soup, url)
        
        return emails
    
    def _extract_emails_advanced(self, soup, url):
        """
        Extraction d'emails avec techniques avancées
        """
        
        emails = set()
        
        # 1. Recherche regex dans texte visible
        text_content = soup.get_text(' ', strip=True)  # Espaces entre éléments
        found_emails = self.email_pattern.findall(text_content)
        # Reconstruction depuis findall (qui retourne tuples avec groupes)
        for match in re.finditer(self.email_pattern, text_content):
            emails.add(match.group(0))
        
        # 2. Liens mailto
        mailto_links = soup.find_all('a', href=re.compile(r'^mailto:', re.I))
        for link in mailto_links:
            href = link.get('href', '')
            if href.lower().startswith('mailto:'):
                email = href[7:].split('?')[0].split('&')[0]
                if self._is_valid_email_format(email):
                    emails.add(email)
        
        # 3. Attributs data-email, data-mail
        for attr_name in ['data-email', 'data-mail', 'data-contact-email', 'data-contact']:
            elements = soup.find_all(attrs={attr_name: True})
            for elem in elements:
                email = elem.get(attr_name, '')
                if self._is_valid_email_format(email):
                    emails.add(email)
        
        # 4. Patterns obfusqués simples
        # email [at] domain [dot] com
        obfuscated_text = text_content.lower()
        obfuscated_pattern = re.compile(
            r'([a-z0-9._-]+)\s*\[at\]\s*([a-z0-9.-]+)\s*\[dot\]\s*([a-z]{2,})',
            re.I
        )
        
        for match in obfuscated_pattern.finditer(obfuscated_text):
            deobfuscated = f"{match.group(1)}@{match.group(2)}.{match.group(3)}"
            if self._is_valid_email_format(deobfuscated):
                emails.add(deobfuscated)
        
        # 5. JavaScript variables (basique)
        scripts = soup.find_all('script')
        for script in scripts:
            if script.string:
                script_emails = self.email_pattern.findall(script.string)
                for match in re.finditer(self.email_pattern, script.string):
                    email = match.group(0)
                    if self._is_valid_email_format(email):
                        emails.add(email)
        
        # 6. Meta tags
        meta_tags = soup.find_all('meta')
        for meta in meta_tags:
            content = meta.get('content', '')
            if '@' in content:
                meta_emails = self.email_pattern.findall(content)
                for match in re.finditer(self.email_pattern, content):
                    email = match.group(0)
                    if self._is_valid_email_format(email):
                        emails.add(email)
        
        return emails
    
    def _get_smart_headers(self, domain):
        """
        Headers intelligents basés sur le domaine
        """
        
        return {
            'User-Agent': random.choice(self.user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-GB,en-US;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0',
            'DNT': '1',
            'Referer': f'https://www.google.com/',  # Simule arrivée depuis Google
        }
    
    def _get_mobile_headers(self):
        """
        Headers mobile (souvent moins bloqués)
        """
        
        mobile_agents = [
            'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',
            'Mozilla/5.0 (Android 14; Mobile; rv:120.0) Gecko/120.0 Firefox/120.0',
            'Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/120.0.0.0 Mobile/15E148 Safari/604.1'
        ]
        
        return {
            'User-Agent': random.choice(mobile_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-GB,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
    
    def _is_valid_email_format(self, email):
        """
        Validation basique format email
        """
        
        if not email or len(email) < 5 or len(email) > 100:
            return False
        
        return bool(self.email_pattern.match(email))
    
    def _is_valid_business_email(self, email, domain):
        """
        Validation email business (filtrée)
        """
        
        if not self._is_valid_email_format(email):
            return False
        
        email_lower = email.lower()
        
        # Exclusions strictes
        excluded_patterns = [
            'noreply', 'no-reply', 'donotreply', 'mailer-daemon',
            'postmaster', 'webmaster', 'admin@example', 'test@',
            'example@', 'sample@', 'demo@', 'placeholder@',
            'newsletter@example', 'marketing@example',
            'abuse@', 'security@', 'privacy@'
        ]
        
        for pattern in excluded_patterns:
            if pattern in email_lower:
                return False
        
        # Validation domaine email
        try:
            email_domain = email.split('@')[1].lower()
            
            # Exclusion domaines suspects
            spam_domains = ['example.com', 'test.com', 'localhost']
            if email_domain in spam_domains:
                return False
            
        except IndexError:
            return False
        
        return True
    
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
    
    def batch_find_emails(self, urls_data):
        """
        Traitement par batch optimisé
        """
        
        results = []
        
        collector_logger.info(f"🚀 Starting optimized batch email extraction for {len(urls_data)} URLs")
        
        for i, url_data in enumerate(urls_data, 1):
            url = url_data['url']
            domain = url_data.get('domain', self._extract_domain(url))
            
            # Délai aléatoire entre requêtes (anti-détection)
            if i > 1:
                delay = random.uniform(1.0, 2.5)
                time.sleep(delay)
            
            result = self.find_emails(url, domain)
            
            # Ajout métadonnées
            result.update({
                'url': url,
                'domain': domain,
                'processed_at': time.strftime('%Y-%m-%d %H:%M:%S')
            })
            
            results.append(result)
            
            # Logging périodique
            if i % 3 == 0:
                emails_found = sum(1 for r in results if r['emails'])
                collector_logger.info(f"Progress: {i}/{len(urls_data)} URLs processed, {emails_found} with emails")
        
        # Statistiques finales
        total_emails = sum(len(r['emails']) for r in results)
        sites_with_emails = sum(1 for r in results if r['emails'])
        
        collector_logger.info(f"✅ Optimized batch completed: {total_emails} emails found on {sites_with_emails}/{len(urls_data)} sites")
        
        return results