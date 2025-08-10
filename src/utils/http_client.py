# src/utils/http_client.py
"""
Client HTTP robuste avec retry et gestion d'erreurs
"""

import time
import random
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from .logger import collector_logger
from config.settings import USER_AGENTS, SCRAPING_CONFIG

class HTTPClient:
    """Client HTTP robuste avec retry, rotation User-Agent et gestion d'erreurs"""
    
    def __init__(self):
        self.session = requests.Session()
        self._setup_session()
        collector_logger.info("HTTPClient initialized")
    
    def _setup_session(self):
        """Configuration de la session avec retry et headers"""
        
        # Configuration retry
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"]
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        
        # Headers par défaut
        self.session.headers.update({
            'User-Agent': random.choice(USER_AGENTS),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-GB,en-US;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
    
    def _rotate_user_agent(self):
        """Rotation du User-Agent pour éviter la détection"""
        self.session.headers['User-Agent'] = random.choice(USER_AGENTS)
    
    def _add_delay(self):
        """Ajout d'un délai aléatoire entre requêtes"""
        delay = random.uniform(
            SCRAPING_CONFIG['delay_min'],
            SCRAPING_CONFIG['delay_max']
        )
        time.sleep(delay)
    
    def get(self, url, timeout=None, **kwargs):
        """
        Requête GET avec gestion d'erreurs et retry
        
        Args:
            url: URL à récupérer
            timeout: Timeout en secondes
            **kwargs: Arguments supplémentaires pour requests.get
        
        Returns:
            Response object ou None en cas d'erreur
        """
        
        if timeout is None:
            timeout = SCRAPING_CONFIG['timeout']
        
        # Rotation User-Agent
        self._rotate_user_agent()
        
        # Délai anti-détection
        self._add_delay()
        
        try:
            response = self.session.get(url, timeout=timeout, **kwargs)
            response.raise_for_status()
            
            collector_logger.debug(f"GET {url} - Status: {response.status_code}")
            return response
            
        except requests.exceptions.Timeout:
            collector_logger.warning(f"Timeout pour {url}")
            return None
            
        except requests.exceptions.ConnectionError:
            collector_logger.warning(f"Erreur de connexion pour {url}")
            return None
            
        except requests.exceptions.HTTPError as e:
            collector_logger.warning(f"HTTP Error {e.response.status_code} pour {url}")
            return None
            
        except requests.exceptions.RequestException as e:
            collector_logger.warning(f"Erreur de requête pour {url}: {str(e)}")
            return None
    
    def head(self, url, timeout=None, **kwargs):
        """
        Requête HEAD pour vérifier l'existence d'une URL
        
        Args:
            url: URL à vérifier
            timeout: Timeout en secondes
            **kwargs: Arguments supplémentaires
        
        Returns:
            Response object ou None en cas d'erreur
        """
        
        if timeout is None:
            timeout = SCRAPING_CONFIG['timeout']
        
        try:
            response = self.session.head(url, timeout=timeout, **kwargs)
            return response
            
        except requests.exceptions.RequestException:
            return None
    
    def test_connection(self, test_url="https://httpbin.org/get"):
        """
        Test de connexion basique
        
        Args:
            test_url: URL de test
        
        Returns:
            bool: True si la connexion fonctionne
        """
        
        try:
            response = self.get(test_url, timeout=5)
            if response and response.status_code == 200:
                collector_logger.info("Test de connexion réussi")
                return True
            else:
                collector_logger.error("Test de connexion échoué")
                return False
                
        except Exception as e:
            collector_logger.error(f"Erreur lors du test de connexion: {str(e)}")
            return False
    
    def get_with_retry(self, url, max_retries=3, **kwargs):
        """
        Requête GET avec retry manuel
        
        Args:
            url: URL à récupérer
            max_retries: Nombre maximum de tentatives
            **kwargs: Arguments supplémentaires
        
        Returns:
            Response object ou None
        """
        
        for attempt in range(max_retries):
            try:
                response = self.get(url, **kwargs)
                if response:
                    return response
                    
                collector_logger.debug(f"Tentative {attempt + 1}/{max_retries} échouée pour {url}")
                
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Backoff exponentiel
                    
            except Exception as e:
                collector_logger.debug(f"Erreur tentative {attempt + 1}: {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
        
        collector_logger.warning(f"Échec après {max_retries} tentatives pour {url}")
        return None

# Instance globale
http_client = HTTPClient()