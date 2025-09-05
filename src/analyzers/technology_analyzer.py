"""
Technology analyzer using BuiltWith API with caching and batch processing.
"""
import os
import time
import json
import builtwith
from pathlib import Path
from typing import Dict, Any, Optional, List
import requests
from datetime import datetime, timedelta
from ..utils.exceptions import APIError, RateLimitError
from ..utils.logger import analyzer_logger
from config.settings import CACHE_DIR

class TechnologyAnalyzer:
    def __init__(self, cache_duration_days=7):
        self.api_key = os.getenv('BUILTWITH_API_KEY')
        if not self.api_key:
            raise ValueError("BUILTWITH_API_KEY environment variable is not set")
        builtwith.api_key = self.api_key
        
        # Cache configuration
        self.cache_dir = CACHE_DIR / 'technology'
        self.cache_dir.mkdir(exist_ok=True)
        self.cache_duration = timedelta(days=cache_duration_days)
        
        # Rate limiting
        self.daily_limit = 500  # BuiltWith free tier limit
        self.requests_today = 0
        self.last_request_time = None
        
        analyzer_logger.info("TechnologyAnalyzer initialized with caching")

    def analyze_sites_batch(self, urls_data: List[Dict]) -> List[Dict]:
        """
        Analyze multiple websites in batch mode with caching
        
        Args:
            urls_data: List of dictionaries containing URL information
            
        Returns:
            List of dictionaries with technology information
        """
        results = []
        cached_count = 0
        api_count = 0
        
        for url_data in urls_data:
            url = url_data['url']
            domain = url_data.get('domain', '')
            
            try:
                # Check cache first
                cached_data = self._get_from_cache(domain)
                if cached_data:
                    results.append({
                        'url': url,
                        'domain': domain,
                        'technology_data': cached_data,
                        'source': 'cache',
                        'timestamp': datetime.now().isoformat()
                    })
                    cached_count += 1
                    continue
                
                # Respect rate limits
                if self.requests_today >= self.daily_limit:
                    analyzer_logger.warning("BuiltWith API daily limit reached")
                    raise RateLimitError("BuiltWith API daily limit reached")
                
                # Add delay between requests
                if self.last_request_time:
                    time.sleep(1)  # 1 second between requests
                
                # Get fresh data from API
                tech_data = self.analyze_site(url)
                
                # Cache the results
                self._save_to_cache(domain, tech_data)
                
                results.append({
                    'url': url,
                    'domain': domain,
                    'technology_data': tech_data,
                    'source': 'api',
                    'timestamp': datetime.now().isoformat()
                })
                
                api_count += 1
                self.requests_today += 1
                self.last_request_time = datetime.now()
                
            except RateLimitError as e:
                analyzer_logger.error(f"Rate limit exceeded for {url}: {str(e)}")
                break
            except Exception as e:
                analyzer_logger.error(f"Error analyzing {url}: {str(e)}")
                results.append({
                    'url': url,
                    'domain': domain,
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                })
        
        analyzer_logger.info(f"Batch complete: {cached_count} from cache, {api_count} from API")
        return results

    def analyze_site(self, url: str) -> Dict[str, Any]:
        """
        Analyze a single website using BuiltWith API
        
        Args:
            url: Website URL to analyze
            
        Returns:
            Dict containing technology information
        """
        try:
            # Get technology data from BuiltWith
            tech_data = builtwith.parse(url)
            
            # Process and structure the data
            technologies = {
                'cms': self._extract_cms(tech_data),
                'frameworks': self._extract_frameworks(tech_data),
                'analytics': self._extract_analytics(tech_data),
                'javascript': self._extract_javascript(tech_data),
                'server': self._extract_server(tech_data),
                'responsive': self._check_responsive(tech_data),
                'ecommerce': self._check_ecommerce(tech_data),
                'raw_data': tech_data,
                'analyzed_at': datetime.now().isoformat()
            }
            
            return technologies
            
        except Exception as e:
            if 'rate limit' in str(e).lower():
                raise RateLimitError(f"BuiltWith API rate limit exceeded")
            raise APIError(f"BuiltWith API error: {str(e)}")

    def _get_cache_path(self, domain: str) -> Path:
        """Get cache file path for a domain"""
        return self.cache_dir / f"{domain.replace('.', '_')}.json"

    def _get_from_cache(self, domain: str) -> Optional[Dict]:
        """Get technology data from cache if available and not expired"""
        cache_file = self._get_cache_path(domain)
        
        if cache_file.exists():
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    cached_data = json.load(f)
                
                # Check if cache is expired
                cached_time = datetime.fromisoformat(cached_data['analyzed_at'])
                if datetime.now() - cached_time <= self.cache_duration:
                    return cached_data
            except Exception as e:
                analyzer_logger.warning(f"Cache read error for {domain}: {str(e)}")
        
        return None

    def _save_to_cache(self, domain: str, data: Dict):
        """Save technology data to cache"""
        cache_file = self._get_cache_path(domain)
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            analyzer_logger.warning(f"Cache write error for {domain}: {str(e)}")

    def _extract_cms(self, data: Dict) -> Optional[str]:
        """Extract CMS information"""
        cms_list = data.get('cms', [])
        return cms_list[0] if cms_list else None

    def _extract_frameworks(self, data: Dict) -> list:
        """Extract framework information"""
        frameworks = []
        if 'framework' in data:
            frameworks.extend(data['framework'])
        if 'programming-languages' in data:
            frameworks.extend(data['programming-languages'])
        return list(set(frameworks))

    def _extract_analytics(self, data: Dict) -> list:
        """Extract analytics tools"""
        return data.get('analytics', [])

    def _extract_javascript(self, data: Dict) -> list:
        """Extract JavaScript libraries/frameworks"""
        js_tech = []
        if 'javascript-frameworks' in data:
            js_tech.extend(data['javascript-frameworks'])
        if 'javascript-libraries' in data:
            js_tech.extend(data['javascript-libraries'])
        return list(set(js_tech))

    def _extract_server(self, data: Dict) -> Optional[str]:
        """Extract server information"""
        servers = data.get('web-servers', [])
        return servers[0] if servers else None

    def _check_responsive(self, data: Dict) -> bool:
        """Check if the site is responsive"""
        mobile_frameworks = data.get('mobile-frameworks', [])
        responsive_frameworks = [
            'Bootstrap', 'Foundation', 'Material-UI', 'Tailwind CSS',
            'Bulma', 'Semantic UI', 'UIkit'
        ]
        return any(framework in mobile_frameworks for framework in responsive_frameworks)

    def _check_ecommerce(self, data: Dict) -> Dict[str, Any]:
        """Detect e-commerce platforms and features"""
        ecommerce_info = {
            'platform': None,
            'features': [],
            'has_ecommerce': False
        }
        
        # Known e-commerce platforms
        ecommerce_platforms = {
            'shopify': ['Shopify'],
            'woocommerce': ['WooCommerce'],
            'magento': ['Magento', 'Adobe Commerce'],
            'prestashop': ['PrestaShop'],
            'opencart': ['OpenCart'],
            'bigcommerce': ['BigCommerce']
        }
        
        # E-commerce related features
        ecommerce_features = [
            'Cart Functionality',
            'Payment Processor',
            'Checkout',
            'Product Management',
            'Inventory Management'
        ]
        
        # Check ecommerce platforms
        for platform, signatures in ecommerce_platforms.items():
            for cms in data.get('cms', []):
                if any(sig.lower() in cms.lower() for sig in signatures):
                    ecommerce_info['platform'] = platform
                    ecommerce_info['has_ecommerce'] = True
                    break
        
        # Check payment processors
        payment_processors = data.get('payment-processors', [])
        if payment_processors:
            ecommerce_info['features'].extend(payment_processors)
            ecommerce_info['has_ecommerce'] = True
        
        # Check shopping cart systems
        cart_systems = data.get('cart-functionality', [])
        if cart_systems:
            ecommerce_info['features'].extend(cart_systems)
            ecommerce_info['has_ecommerce'] = True
        
        return ecommerce_info
