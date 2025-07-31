import requests
import time
import random
from config.settings import SCRAPING_CONFIG, USER_AGENTS
from src.utils.logger import collector_logger, error_logger

class HTTPClient:
    """Client HTTP robuste avec retry automatique"""
    
    def __init__(self):
        self.session = requests.Session()
        collector_logger.info("HTTPClient initialized")

    def get(self, url, **kwargs):
        """
        Effectue une requête GET avec retry automatique
        
        Args:
            url: URL à requêter
            **kwargs: Arguments additionnels pour requests
            
        Returns:
            Response object ou None si échec
        """
        
        for attempt in range(SCRAPING_CONFIG['max_retries']):
            try:
                # Rotation des User-Agents
                self.session.headers['User-Agent'] = random.choice(USER_AGENTS)
                
                # Requête avec timeout
                response = self.session.get(
                    url, 
                    timeout=SCRAPING_CONFIG['request_timeout'], 
                    **kwargs
                )
                response.raise_for_status()
                
                collector_logger.debug(f"✅ Success: {url}")
                return response
                
            except requests.exceptions.RequestException as e:
                msg = f"❌ Request error {url} (attempt {attempt+1}): {e}"
                
                if attempt == SCRAPING_CONFIG['max_retries'] - 1:
                    error_logger.error(msg)
                    return None
                
                collector_logger.warning(msg)
                
                # Délai progressif entre tentatives
                time.sleep(SCRAPING_CONFIG['delay_between_requests'] * (attempt + 1))

# Instance globale
http_client = HTTPClient()

# Export pour compatibilité
__all__ = ["HTTPClient", "http_client"]