# src/analyzers/email_finder.py
# VERSION AMÉLIORÉE : Scraping + Hunter.io API
import urllib3
import warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
warnings.filterwarnings('ignore', message='Unverified HTTPS request')
import requests
import re
import time
import random
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from src.utils.logger import collector_logger, error_logger
from config.api_keys import APIKeys

class EmailFinder:
    """
    Email Finder Hybride - Combine Hunter.io API + Scraping intelligent
    Maximise le taux de succès avec approche multi-stratégies
    """
    
    def __init__(self, include_tech_analysis=False):
        # Hunter.io configuration
        self.hunter_api_key = APIKeys.HUNTER_API_KEY
        self.hunter_base_url = "https://api.hunter.io/v2"
        self.hunter_credits_used = 0
        self.hunter_credits_limit = 50  # Limite gratuite Hunter.io
        
        # Technology detection configuration
        self.include_tech_analysis = include_tech_analysis
        if include_tech_analysis:
            from src.analyzers.tech_detector import TechDetector
            self.tech_detector = TechDetector()
        
        # Pattern regex amélioré pour emails
        self.email_pattern = re.compile(
            r'\b[A-Za-z0-9]([A-Za-z0-9._%-]*[A-Za-z0-9])?@[A-Za-z0-9]([A-Za-z0-9.-]*[A-Za-z0-9])?\.[A-Za-z]{2,}\b'
        )
        
        # Rotation User-Agents
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0',
        ]
        
        # Pages prioritaires pour trouver emails
        self.contact_pages = [
            '/',           # Page principale
            '/contact',    # Contact standard
            '/contact-us', # Contact US
            '/about',      # À propos
            '/about-us',   # About us
            '/team',       # Équipe
            '/staff',      # Personnel
            '/people',     # Personnel
            '/leadership', # Direction
            '/management', # Management
            '/footer',     # Footer
            '/imprint',    # Mentions légales
            '/legal',      # Légal
            '/privacy',    # Privacy policy
            '/support',    # Support
            '/help',       # Aide
        ]
        
        collector_logger.info("EmailFinder Hybrid (Hunter.io + Scraping) initialized")
        
        # Vérification disponibilité Hunter.io
        if self.hunter_api_key:
            self._check_hunter_quota()
    
    def find_emails(self, url, domain=None):
        """
        Trouve des emails avec stratégie hybride optimale
        
        Ordre de priorité:
        1. Hunter.io API (si crédits disponibles)
        2. Scraping intelligent multi-pages
        3. Patterns avancés et obfuscation
        """
        
        if not domain:
            domain = self._extract_domain(url)
        
        collector_logger.info(f"🔍 Hybrid email extraction for {domain}")
        
        all_emails = set()
        sources = []
        
        # STRATÉGIE 1: Hunter.io API (le plus fiable)
        if self.hunter_api_key and self.hunter_credits_used < self.hunter_credits_limit:
            hunter_emails = self._get_emails_from_hunter(domain)
            if hunter_emails:
                all_emails.update(hunter_emails)
                sources.append('hunter_api')
                collector_logger.info(f"✅ Hunter.io: {len(hunter_emails)} emails found")
                
                # Si Hunter trouve assez d'emails, on peut skip le scraping
                if len(hunter_emails) >= 2:
                    return {
                        'emails': list(all_emails),
                        'source': 'hunter_api',
                        'confidence': 95
                    }
        
        # STRATÉGIE 2: Scraping intelligent (complément ou fallback)
        scraped_emails = self._smart_scrape_website(url, domain)
        if scraped_emails:
            all_emails.update(scraped_emails)
            sources.append('scraping')
            collector_logger.info(f"✅ Scraping: {len(scraped_emails)} emails found")
        
        # STRATÉGIE 3: Recherche Google (si peu de résultats)
        if len(all_emails) < 2:
            google_emails = self._search_emails_google(domain)
            if google_emails:
                all_emails.update(google_emails)
                sources.append('google_search')
                collector_logger.info(f"✅ Google search: {len(google_emails)} emails found")
        
        # Nettoyage et validation finale
        valid_emails = []
        for email in all_emails:
            if self._is_valid_business_email(email, domain):
                valid_emails.append(email.lower().strip())
        
        # Déduplication
        valid_emails = list(set(valid_emails))
        
        # Calcul confidence score
        confidence = self._calculate_confidence(valid_emails, sources)
        
        if valid_emails:
            collector_logger.info(f"✅ Total: {len(valid_emails)} valid emails found for {domain}")
            return {
                'emails': valid_emails,
                'source': '+'.join(sources),
                'confidence': confidence
            }
        else:
            collector_logger.info(f"⚠️ No emails found for {domain}")
            return {
                'emails': [],
                'source': 'none',
                'confidence': 0
            }
    
    def _get_emails_from_hunter(self, domain):
        """
        Récupère les emails via Hunter.io API
        
        Hunter.io offre:
        - Domain Search: Trouve tous les emails d'un domaine
        - Email Finder: Trouve email d'une personne spécifique
        - Email Verifier: Vérifie la validité d'un email
        """
        
        try:
            # Domain Search endpoint
            url = f"{self.hunter_base_url}/domain-search"
            params = {
                'domain': domain,
                'api_key': self.hunter_api_key,
                'limit': 10  # Limite pour économiser les crédits
            }
            
            collector_logger.info(f"🎯 Calling Hunter.io API for {domain}")
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('data', {}).get('emails'):
                    emails = []
                    for email_data in data['data']['emails']:
                        email = email_data.get('value')
                        confidence = email_data.get('confidence', 0)
                        
                        # On garde seulement les emails avec bonne confidence
                        if email and confidence >= 50:
                            emails.append(email)
                    
                    # Mise à jour compteur crédits
                    self.hunter_credits_used += 1
                    
                    collector_logger.info(f"Hunter.io: {len(emails)} emails with good confidence")
                    return emails
                else:
                    collector_logger.info(f"Hunter.io: No emails found for {domain}")
                    return []
                    
            elif response.status_code == 401:
                collector_logger.error("Hunter.io: Invalid API key")
                self.hunter_api_key = None  # Désactive Hunter pour la suite
                return []
                
            elif response.status_code == 429:
                collector_logger.warning("Hunter.io: Rate limit reached")
                return []
                
            else:
                collector_logger.warning(f"Hunter.io: Status {response.status_code}")
                return []
                
        except Exception as e:
            collector_logger.error(f"Hunter.io error: {str(e)}")
            return []
    
    def _check_hunter_quota(self):
        """
        Vérifie le quota restant Hunter.io
        """
        
        try:
            url = f"{self.hunter_base_url}/account"
            params = {'api_key': self.hunter_api_key}
            
            response = requests.get(url, params=params, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                account_data = data.get('data', {})
                
                requests_available = account_data.get('requests', {}).get('searches', {}).get('available', 0)
                requests_used = account_data.get('requests', {}).get('searches', {}).get('used', 0)
                
                collector_logger.info(f"Hunter.io quota: {requests_available} available, {requests_used} used")
                
                # Ajuste la limite selon le quota restant
                self.hunter_credits_limit = min(requests_available, 50)
                
            else:
                collector_logger.warning(f"Could not check Hunter.io quota: {response.status_code}")
                
        except Exception as e:
            collector_logger.warning(f"Hunter.io quota check failed: {str(e)}")
    
    def _smart_scrape_website(self, url, domain):
        """
        Scraping intelligent amélioré avec multiples stratégies
        """
        
        all_emails = set()
        pages_tried = 0
        max_pages = 7  # Plus de pages testées
        
        for page_path in self.contact_pages:
            if pages_tried >= max_pages:
                break
                
            try:
                # Construction URL intelligente
                if page_path == '/':
                    target_url = url
                else:
                    # Essaye plusieurs variations d'URL
                    base_url = f"https://{domain}" if not url.startswith('http') else url.split('/')[0] + '//' + domain
                    target_url = urljoin(base_url, page_path)
                
                collector_logger.debug(f"Scraping: {target_url}")
                
                # Headers sophistiqués
                headers = {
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
                    'Referer': 'https://www.google.com/'
                }
                
                response = requests.get(
                    target_url, 
                    headers=headers,
                    timeout=12,
                    allow_redirects=True,
                    verify=False
                )
                
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    page_emails = self._extract_emails_advanced(soup, target_url)
                    
                    if page_emails:
                        all_emails.update(page_emails)
                        collector_logger.debug(f"Found {len(page_emails)} emails on {page_path}")
                        
                        # Si on trouve assez d'emails, on peut s'arrêter
                        if len(all_emails) >= 3:
                            break
                
                pages_tried += 1
                
                # Délai aléatoire anti-détection
                time.sleep(random.uniform(0.3, 1.0))
                
            except Exception as e:
                collector_logger.debug(f"Error scraping {page_path}: {str(e)}")
                continue
        
        return all_emails
    
    def _extract_emails_advanced(self, soup, url):
        """
        Extraction d'emails avec techniques avancées
        """
        
        emails = set()
        
        # 1. Recherche regex dans texte visible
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
        
        # 3. Attributs data-*
        for attr_name in ['data-email', 'data-mail', 'data-contact-email', 'data-contact', 'data-href']:
            for elem in soup.find_all(attrs={attr_name: True}):
                value = elem.get(attr_name, '')
                if '@' in value:
                    for match in re.finditer(self.email_pattern, value):
                        emails.add(match.group(0))
        
        # 4. Patterns obfusqués
        # email [at] domain [dot] com
        obfuscated_patterns = [
            (r'([a-z0-9._-]+)\s*\[at\]\s*([a-z0-9.-]+)\s*\[dot\]\s*([a-z]{2,})', r'\1@\2.\3'),
            (r'([a-z0-9._-]+)\s*\(at\)\s*([a-z0-9.-]+)\s*\(dot\)\s*([a-z]{2,})', r'\1@\2.\3'),
            (r'([a-z0-9._-]+)\s*@\s*([a-z0-9.-]+)\s*\.\s*([a-z]{2,})', r'\1@\2.\3'),
            (r'([a-z0-9._-]+)\s+at\s+([a-z0-9.-]+)\s+dot\s+([a-z]{2,})', r'\1@\2.\3'),
        ]
        
        text_lower = text_content.lower()
        for pattern, replacement in obfuscated_patterns:
            for match in re.finditer(pattern, text_lower, re.I):
                deobfuscated = re.sub(pattern, replacement, match.group(0))
                if self._is_valid_email_format(deobfuscated):
                    emails.add(deobfuscated)
        
        # 5. JavaScript variables
        for script in soup.find_all('script'):
            if script.string:
                # Recherche emails dans le JavaScript
                for match in re.finditer(self.email_pattern, script.string):
                    email = match.group(0)
                    if self._is_valid_email_format(email):
                        emails.add(email)
                
                # Recherche variables JavaScript contenant emails
                js_email_patterns = [
                    r'var\s+\w+\s*=\s*["\']([^"\']+@[^"\']+)["\']',
                    r'email\s*:\s*["\']([^"\']+@[^"\']+)["\']',
                    r'contact\s*:\s*["\']([^"\']+@[^"\']+)["\']',
                ]
                
                for pattern in js_email_patterns:
                    for match in re.finditer(pattern, script.string, re.I):
                        email = match.group(1)
                        if self._is_valid_email_format(email):
                            emails.add(email)
        
        # 6. Meta tags et JSON-LD
        for meta in soup.find_all('meta'):
            content = meta.get('content', '')
            if '@' in content:
                for match in re.finditer(self.email_pattern, content):
                    emails.add(match.group(0))
        
        # 7. Structured data (JSON-LD)
        for script in soup.find_all('script', type='application/ld+json'):
            if script.string:
                try:
                    import json
                    data = json.loads(script.string)
                    # Recherche récursive dans le JSON
                    emails.update(self._extract_emails_from_json(data))
                except:
                    pass
        
        return emails
    
    def _extract_emails_from_json(self, obj, found_emails=None):
        """
        Extrait les emails depuis une structure JSON (récursif)
        """
        if found_emails is None:
            found_emails = set()
        
        if isinstance(obj, dict):
            for key, value in obj.items():
                if isinstance(value, str) and '@' in value:
                    for match in re.finditer(self.email_pattern, value):
                        found_emails.add(match.group(0))
                elif isinstance(value, (dict, list)):
                    self._extract_emails_from_json(value, found_emails)
        elif isinstance(obj, list):
            for item in obj:
                self._extract_emails_from_json(item, found_emails)
        
        return found_emails
    
    def _search_emails_google(self, domain):
        """
        Recherche d'emails via Google Search (fallback)
        """
        
        try:
            # Construction requête Google
            query = f'site:{domain} email OR contact OR "email address" OR "@{domain}"'
            
            # Utilise Google Custom Search API si disponible
            if hasattr(APIKeys, 'GOOGLE_API_KEY') and APIKeys.GOOGLE_API_KEY:
                return self._google_cse_search(domain, query)
            else:
                # Fallback: scraping de la page contact si elle existe
                return set()
                
        except Exception as e:
            collector_logger.debug(f"Google search error: {str(e)}")
            return set()
    
    def _google_cse_search(self, domain, query):
        """
        Utilise Google Custom Search API pour trouver des emails
        """
        
        try:
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                'key': APIKeys.GOOGLE_API_KEY,
                'cx': APIKeys.GOOGLE_SEARCH_ENGINE_ID,
                'q': query,
                'num': 5
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                emails = set()
                
                if 'items' in data:
                    for item in data['items']:
                        # Cherche emails dans les snippets
                        snippet = item.get('snippet', '')
                        for match in re.finditer(self.email_pattern, snippet):
                            email = match.group(0)
                            if self._is_valid_business_email(email, domain):
                                emails.add(email)
                
                return emails
            
            return set()
            
        except Exception as e:
            collector_logger.debug(f"Google CSE error: {str(e)}")
            return set()
    
    def _calculate_confidence(self, emails, sources):
        """
        Calcule un score de confiance basé sur les sources
        """
        
        if not emails:
            return 0
        
        base_score = 50
        
        if 'hunter_api' in sources:
            base_score = 95
        elif 'scraping' in sources and 'google_search' in sources:
            base_score = 75
        elif 'scraping' in sources:
            base_score = 65
        elif 'google_search' in sources:
            base_score = 55
        
        # Bonus pour multiple emails
        if len(emails) >= 3:
            base_score = min(100, base_score + 10)
        elif len(emails) >= 2:
            base_score = min(100, base_score + 5)
        
        return base_score
    
    def _is_valid_email_format(self, email):
        """
        Validation basique format email
        """
        
        if not email or len(email) < 5 or len(email) > 100:
            return False
        
        # Doit contenir @ et .
        if '@' not in email or '.' not in email:
            return False
        
        # Validation regex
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
            'your-email', 'email@domain', 'name@company',
            'info@example', 'contact@example', 'sales@example',
            'username@', 'user@', 'you@', 'me@', 'name@',
        ]
        
        for pattern in excluded_patterns:
            if pattern in email_lower:
                return False
        
        # Validation domaine email
        try:
            email_domain = email.split('@')[1].lower()
            
            # Exclusion domaines génériques
            generic_domains = [
                'example.com', 'example.co.uk', 'test.com', 'localhost',
                'domain.com', 'company.com', 'website.com', 'site.com',
                'email.com', 'mail.com', 'gmail.com', 'yahoo.com',
                'hotmail.com', 'outlook.com'
            ]
            
            if email_domain in generic_domains:
                return False
            
            # Préférence pour emails du même domaine (optionnel)
            # Peut être désactivé si trop restrictif
            # if domain and domain not in email_domain and email_domain not in domain:
            #     return False
            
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
        Traitement par batch optimisé avec stratégie hybride
        """
        
        results = []
        
        collector_logger.info(f"🚀 Starting HYBRID batch email extraction for {len(urls_data)} URLs")
        collector_logger.info(f"📊 Hunter.io credits available: {self.hunter_credits_limit - self.hunter_credits_used}")
        
        for i, url_data in enumerate(urls_data, 1):
            url = url_data['url']
            domain = url_data.get('domain', self._extract_domain(url))
            
            # Délai aléatoire entre requêtes (anti-détection)
            if i > 1:
                delay = random.uniform(0.5, 1.5)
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
            if i % 5 == 0:
                emails_found = sum(1 for r in results if r['emails'])
                total_emails = sum(len(r['emails']) for r in results)
                collector_logger.info(f"Progress: {i}/{len(urls_data)} URLs | {emails_found} sites with emails | {total_emails} total emails")
        
        # Statistiques finales
        total_emails = sum(len(r['emails']) for r in results)
        sites_with_emails = sum(1 for r in results if r['emails'])
        
        # Statistiques par source
        source_stats = {}
        for r in results:
            source = r.get('source', 'none')
            source_stats[source] = source_stats.get(source, 0) + 1
        
        collector_logger.info("=" * 60)
        collector_logger.info(f"✅ HYBRID BATCH COMPLETED")
        collector_logger.info(f"📊 Results: {sites_with_emails}/{len(urls_data)} sites with emails ({sites_with_emails*100/len(urls_data):.1f}%)")
        collector_logger.info(f"📧 Total emails: {total_emails}")
        collector_logger.info(f"🎯 Hunter.io credits used: {self.hunter_credits_used}")
        
        collector_logger.info("📈 Sources breakdown:")
        for source, count in source_stats.items():
            collector_logger.info(f"   • {source}: {count} sites")
        
        return results
    
    def test_hunter_connection(self):
        """
        Test la connexion Hunter.io et affiche les infos du compte
        """
        
        if not self.hunter_api_key:
            collector_logger.error("No Hunter.io API key configured")
            return False
        
        try:
            url = f"{self.hunter_base_url}/account"
            params = {'api_key': self.hunter_api_key}
            
            response = requests.get(url, params=params, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                account = data.get('data', {})
                
                collector_logger.info("=" * 50)
                collector_logger.info("✅ Hunter.io CONNECTION SUCCESSFUL")
                collector_logger.info(f"📧 Email: {account.get('email', 'N/A')}")
                collector_logger.info(f"🏢 Plan: {account.get('plan_name', 'Free')}")
                
                requests_info = account.get('requests', {}).get('searches', {})
                collector_logger.info(f"🎯 Domain searches: {requests_info.get('used', 0)}/{requests_info.get('available', 0) + requests_info.get('used', 0)}")
                
                collector_logger.info("=" * 50)
                return True
                
            else:
                collector_logger.error(f"Hunter.io error: Status {response.status_code}")
                return False
                
        except Exception as e:
            collector_logger.error(f"Hunter.io connection test failed: {str(e)}")
            return False
    
    def _analyze_technologies(self, domain):
        """Analyze technologies used on the domain"""
        try:
            tech_data = self.tech_detector.analyze_domain(domain)
            if not tech_data:
                return self._get_empty_tech_data()
                
            technologies = tech_data['technologies']
            
            # Calculate confidence score based on completeness
            tech_score = 0
            if technologies.get('cms'): tech_score += 20
            if technologies.get('framework'): tech_score += 20
            if technologies.get('ecommerce'): tech_score += 20
            if technologies.get('analytics'): tech_score += 20
            if technologies.get('hosting'): tech_score += 20
            
            return {
                'cms_detected': [t['name'] for t in technologies.get('cms', [])],
                'frameworks_detected': [t['name'] for t in technologies.get('framework', [])],
                'ecommerce_platform': [t['name'] for t in technologies.get('ecommerce', [])],
                'analytics_tools': [t['name'] for t in technologies.get('analytics', [])],
                'hosting_provider': [t['name'] for t in technologies.get('hosting', [])],
                'tech_confidence_score': tech_score
            }
            
        except Exception as e:
            collector_logger.error(f"Error analyzing technologies for {domain}: {str(e)}")
            return self._get_empty_tech_data()
    
    def _get_empty_tech_data(self):
        """Return empty technology data structure"""
        return {
            'cms_detected': [],
            'frameworks_detected': [],
            'ecommerce_platform': [],
            'analytics_tools': [],
            'hosting_provider': [],
            'tech_confidence_score': 0
        }
