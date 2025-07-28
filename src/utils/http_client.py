import requests, time, random

__all__ = ["HTTPClient", "http_client"]
from uk_market_analyzer.config.settings import SCRAPING_CONFIG, USER_AGENTS
from src.utils.logger import collector_logger, error_logger

class HTTPClient:
    def __init__(self):
        self.session = requests.Session()

    def get(self, url, **kwargs):
        for attempt in range(SCRAPING_CONFIG['max_retries']):
            try:
                self.session.headers['User-Agent'] = random.choice(USER_AGENTS)
                response = self.session.get(url, timeout=SCRAPING_CONFIG['request_timeout'], **kwargs)
                response.raise_for_status()
                collector_logger.info(f"✅ Succès: {url}")
                return response
            except requests.exceptions.RequestException as e:
                msg = f"❌ Erreur requête {url} (tentative {attempt+1}): {e}"
                if attempt == SCRAPING_CONFIG['max_retries'] - 1:
                    error_logger.error(msg)
                    return None
                collector_logger.warning(msg)
                time.sleep(SCRAPING_CONFIG['delay_between_requests'] * (attempt+1))

http_client = HTTPClient()
